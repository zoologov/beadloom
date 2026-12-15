# BDL UX Feedback Log

> Defects and awkward edges found while developing and dogfooding Beadloom, on itself and on an
> anonymised downstream project. This file holds **open entries only**. It was cut down on
> 2026-10-05: closed and excluded entries and the chronology moved, unchanged, to
> `archive/BDL-UX-Issues-closed.md`. What shipped is in the GitHub releases.
>
> **No hand-written tally.** The log is declared as `issue_log:` in `.beadloom/config.yml`, and
> `beadloom issue-number check` reads it for duplicate, unwritten and unclaimed numbers. No
> command computes open or closed counts, so a count written here would be a claim nobody checks.
>
> **How to use.** Take a number with `beadloom issue-number allocate --holder <bead-id>`, add the
> entry under **Open Issues** in descending order, and add its row to the index. When an entry is
> fixed, move its text to the archive with a dated line of evidence. If its number is 262 or
> higher, leave a one-line stub under **Closed numbers that must stay written**: the check fails
> on a claimed number the log no longer writes.
>
> **Each entry is a measurement with a date.** Re-measure before acting on an old one: of six
> entries checked on 2026-09-08, three had gone false.

---

## Template

```markdown
### [YYYY-MM-DD] Short description

**Severity:** low | medium | high | critical
**Command:** `beadloom <command>`
**Context:** What were you trying to do?
**Issue:** What went wrong or felt awkward?
**Expected:** What would be better?
**Workaround:** How did you work around it? (if applicable)
```

---

## Open Issues

> 326–350 filed 2026-10-18 from the first outside adopter's two-day log (an anonymised monorepo: Python backend under `backend/` with uv, FSD frontend, self-hosted GitLab CE), measured there on 2026-10-16/17 and the quoted source lines re-read here; intake bead `beadloom-71k0`.
> Re-measured 2026-10-20 on 9.0.0 (BDL-083 S3, the code of `main` at `41245dc7`): each open entry
> was re-run by its own command. 21 closed with dated evidence and #352 was archived as a
> duplicate of #292, all in `archive/BDL-UX-Issues-closed.md`. Every entry left here names its
> bead in the index, or waits on the owner's ruling listed in the BDL-083 PLAN, and carries
> `measured_on`. The evidence files are `docs/features/BDL-083/s3/S3a.md` to `S3f.md`; 358 to
> 365 were filed from what the measurement found.
> Ruled 2026-10-20 by the owner (BDL-083 S4 step 0, `beadloom-ba9w.28`): ten entries left the
> open index for the archive with the ruling and its reason — #198, #178, #168 and #73 as Won't
> fix, #187 as External, #219 on option (b) as shipped, #293 and #353 on their evidence, #154
> and #155 as research. The ruling on each live entry that had one is written under its
> `measured_on` line, and no entry here waits on a ruling.

### Index

| No | Date | Severity | What | Bead |
|---|---|---|---|---|
| 366 | 2026-10-20 | medium | a file under a declared test root is honoured as a test for binding and read as code for freshness when the root lies inside the sources: the site scaffold's 33 e2e specs (54 files) pair with `services/vitepress-site.md`, so a browser-test edit marks the site's document stale; and a node whose only files are tests would read the false reason `files_owned_by_nested_nodes` (the hand-back of entry 349, ruled by the owner 2026-10-20: the same rule, the specs leave the pair surface 847 -> 814) | `beadloom-ba9w.30` |
| 367 | 2026-10-21 | medium | a table under a `## Axes` subsection is placed by nothing: decision-reason reports the 16 subsection tables of BDL-083's RFC NOT CLASSIFIED before and after entry 316 (58 and 58), while the flat table under `## Axes` is judged; the rule for the nearest placing heading waits for the owner's word before code | `beadloom-awx4` |
| 368 | 2026-10-21 | low | `waves` prints the declared axes' seed as one string joining every derivation block (2479 characters on BDL-083's RFC, 16 blocks) and the unreached counts the same way, where the per-block fields are already read | `beadloom-ovc9` |
| 369 | 2026-10-21 | low | a ruled-out scope-check finding repeats the axis names once per table that rules the node out (`callers`, `branches`, `callers`, `branches` on `axes_section.py`) | `beadloom-jbbi` |
| 370 | 2026-10-21 | high | a CRLF code file reads `stale (hash_changed)` on every run of a freshly indexed, committed tree: the index hashes the bytes and sync-check hashes the newline-translated text, so a checkout with autocrlf reads every code file stale forever (the Windows class entry 353 left unmeasured); which content both sides hash waits for the owner's word | `beadloom-tvap` |
| 371 | 2026-10-21 | medium | the TUI's graph tree shows an edge only tests import through as a code edge, while `ctx`, `why`, the Mermaid graph, C4, `docs polish`, the portal and the viewer show it apart after entry 338; the ruling names every reader | `beadloom-1mpi` |
| 372 | 2026-10-21 | medium | `sync-update --pair <doc> --code <file>` narrowed to one pair also marks the document's other pairs ok (observed by two beads on 2026-10-21: four site-generation SPEC pairs, then two doc-sync README pairs that read `symbols_changed`), so a narrowed attestation attests more than it names and says nothing about it | `beadloom-e8ds` |
| 373 | 2026-10-21 | high | an incremental reindex after a committed code edit reads the pair `ok` when no `sync-check` ran between the full reindex and the edit (observed once by the bead of entry 366 on the fixture; with a first check the same sequence reads stale), so the first judgement over an edit is made after its hash is recorded | `beadloom-gri6` |
| 374 | 2026-10-21 | high | no verdict names the beadloom that produced it: a released 9.0.0 installed ahead of `.venv/bin` on PATH measured the branch's tree and index with the old code for an hour, `landing-check` answered `No such command`, a bead's attestations re-ran the defect it was fixing, and two of the three observations behind entry 372 had most likely run the same way | `beadloom-ub74` |
| 375 | 2026-10-21 | high | `sync-check` reports no untracked file for a committed source file that is not a `*.py` directly in the node's directory: a `.ts` file or a nested `.py` reads rc 0 with no row until a reindex (found by S4T on `68e8aa8d` and the S4 code alike; the rule waits for the owner's word) | `beadloom-m9b6` |
| 376 | 2026-10-21 | medium | four lists say which files are code and the onboarding scanner's differs from the index's (`.rb` in, `.mjs`, `.cjs`, `.kts`, `.swift` and the C family out), so `init` scans a different set than the index reads; the watchers and the reindex walk keep copies too | `beadloom-gzla` |
| 377 | 2026-10-21 | medium | `beadloom watch` watches the fixed folders `docs`, `src`, `lib`, `app` and not the scan paths, so on a monorepo it watches no code folder; the two watchers keep two filters, and the docs-audit language fact keeps a mapping that disagrees with the index's | `beadloom-ywff` |
| 378 | 2026-10-22 | low | a full reindex spends most of its 13 s mapping git activity (514k `NodeSource` constructions, about 5.7 s) and mirroring test paths (about 6.7 s); no verdict is wrong, the cost lands on the hook and the Gate; deferred to S5 | `beadloom-idzq` |
| 379 | 2026-10-22 | low | `status` skips a node's context size on any database error without a word (a superclass handler outside the vc0c pin), the TUI re-runs the check per surface over a lock at 5 s each, and the app cannot mount over a locked index (WAL pragma); deferred to S5 | `beadloom-j8cx` |
| 380 | 2026-10-23 | medium | `doctor`'s source-coverage check answers `[ok] … skipping` over a locked index through two catch-all handlers, one of them reached over a locked `sync_state`; the separator check raises where the two narrowed checks say not run | `beadloom-vvxy` |
| 381 | 2026-10-23 | low | `context_oracle.search.has_fts5` answers False over a locked index, so search takes the no-FTS5 path where the index was only unreadable; deferred to S5 | `beadloom-xn6k` |
| 382 | 2026-10-24 | low | `doctor`'s first four checks guard no index read, so over a locked index the run raises before any row and the CLI exits 1 with a traceback; the source-coverage check derives the root from `PRAGMA database_list` and ignores the `project_root` it receives; amended: `_check_file_owner`'s read and `_check_symbol_drift`'s per-pair read are unguarded too; deferred to S5 | `beadloom-sx7i` |
| 383 | 2026-10-24 | high | the Go import resolver attributes a package import to the owner of the package's first file by `source` alone (`get_owning_ref_id`), not through `FileOwnership.owner_of`, so a Go file annotated `// beadloom:` has two owners in one graph — the #342 class, reproduced through `reindex` on a three-node project | `beadloom-4epc` |
| 384 | 2026-10-24 | medium | the portal's Doctor card reads `PASS`, `0 errors, 0 warnings` over a check doctor did not run (`9 check(s) clean; 1 check(s) not run (index_separator)`); the separator check drops the findings of earlier tables when a later one cannot be read | `beadloom-zw6d` |
| 385 | 2026-10-24 | low | the verdict-room scenario `room_extras.feature:31` asserts the room lacks the `search` extra, so in a room installed with `--all-extras` it and the seven suites that judge it fail (8 of 15647); predates S4; deferred to S5 | `beadloom-nmoy` |
| 386 | 2026-10-24 | low | a dashboard or site build over an index whose `code_imports` lacks `file_path` raises `LintError` before doctor's row can name the shape, so the portal cannot be built over an index an older Beadloom wrote; the error is honest; deferred to S5 | `beadloom-up9a` |
| 387 | 2026-10-24 | medium | `doctor`'s closing line and the portal's Doctor card call a check that ran in part 'not run' while still counting its warnings — `0 check(s): 0 error(s), 2 warning(s), 0 info; 1 check(s) not run (index_separator)` counts warnings from zero checks; the wording rule awaits the owner | `beadloom-2hd2` |
| 388 | 2026-10-24 | low | a Go package whose files have two owners is attributed by file-name order (the first non-test `.go` file's owner decides the edge), where the JVM resolver answers None when folder owners disagree; the rule awaits the owner; deferred to S5 | `beadloom-qzau` |
| 389 | 2026-10-24 | low | three strings inside the code still describe the pre-S4 behaviour — `git_root.py:7` and `docsync.py:449` say `sync-check --since` reads `git show` (it reads `git cat-file --filters`), the viewer legend says `stale docs` (the portal counts pairs), the published-docs reason docstring predates its S4 change; the S4W tech-writer edits `docs/` only | `beadloom-3tnn` |
| 390 | 2026-10-24 | medium | the portal's published-docs badge calls a document whose pair is `missing`, `unverified` or `exempt` 'reference — not tied to a code symbol' (a `missing` pair blocks the Gate yet reads as reference), the choice depends on row order, and its `check_sync` omits `section_requirements` so `incomplete` rows never reach it; the badge rule awaits the owner | `beadloom-ky4s` |
| 391 | 2026-10-24 | low | the dashboard's AlertBanner still says 'stale docs' against the pair-counting ruling (#362), and six scaffold comments and test titles keep the document wording; deferred to S5 | `beadloom-wthf` |
| 392 | 2026-10-24 | medium | a document edited after the index, over unchanged code, reads `stale (hash_changed)` on every pair until a reindex — the fact is true (the index holds the old hash), the word is false (the document moved after the code, not the code after the document); the same on 9.0.0 | `beadloom-597t` |
| 393 | 2026-10-24 | medium | the separator check that read most of the index clean and could not read one table emits only NOT_RUN rows, so the partly-run rule (#387) still calls it 'not run'; a check states what it read in an OK row | `beadloom-2w8u` |
| 394 | 2026-10-24 | medium | `sync-update --check` prints `[ok]` for a `missing` or `unverified` pair — the one command that shows what would be attested calls a Gate-blocking pair ok; the row names the pair's own verdict through `sync-check`'s formatter | `beadloom-9r6o` |
| 525 | 2026-10-28 | low | the MCP `complete_bead` tool (`test suite failed: no tests ran`, remediation `run uv run pytest`), the installed pre-commit hook's ruff leg (`Warning: ruff lint violations` from whichever ruff PATH holds) and the `setup-ai-techwriter` pipelines (`uv sync --extra dev --extra languages` → `Extra dev is not defined`, `uv run pytest`) run this repository's toolchain for a project declaring only `[project]`; #490's class outside the composed flow; S5 | `beadloom-uec1` |
| 528 | 2026-10-28 | low | doctor's version row reads `Beadloom could not read pyproject.toml (version is not a string)` over a `version = 1` it read, while #487's CLAUDE.md sentence over the same file reads `read no version from`; the class ruling 18 named for #496, left in the number, float and null shapes; S5 by the freeze — owner question 24 asks whether ruling 18 pulls it into S4 | `beadloom-353b` |
| 539 | 2026-12-16 | high | Python 3.10 rejects a UTC clock ending in Z while aggregating test edges | `beadloom-ba9w.34` |
| 538 | 2026-12-15 | high | the S4 ownership test needs the machine to supply an identity for its second git commit | `beadloom-ba9w.33` |
| 537 | 2026-12-15 | medium | a form feed or a heredoc opened in interpolation exposes a literal rspec declaration on refresh and in doctor | `beadloom-ba9w.32` |
| 536 | 2026-11-22 | medium | a valid quoted Ruby heredoc delimiter `RUBY-1` still leaves `gem "rspec"` as a declaration after #531, rendering Tests rspec and doctor OK; quoted delimiters follow Ruby’s measured rule, not an identifier-only pattern; S4 | `beadloom-dni5` |
| 535 | 2026-11-22 | low | the S3 parallel override has `until: 2026-11-03`, and `waves` on 2026-11-22 reports both `expired_override` and `inert_override` while continuing to apply it; an expired stand-down must not remain active; S5 | `beadloom-88r5` |
| 534 | 2026-11-22 | low | the CHANGELOG entry for #487 says 30 projects split 20 without a fact line and 10 with one; the coordinator’s cell-by-cell recount is 16 changed fallback cells and 14 byte-identical fact-line cells; an S4 documentation regression | `beadloom-jtf4` |
| 533 | 2026-11-22 | medium | a `package.json` whose top level is `[]` makes `init --bootstrap -y` exit 1 with `AttributeError: list object has no attribute get` at both `940715cc` and current HEAD; S5 by the freeze because it is not an S4 regression | `beadloom-96e4` |
| 532 | 2026-11-22 | medium | doctor reads OK for `Tests: pytest-cov` at both the S4 base and current HEAD; current refresh correctly writes no Tests line for the plugin alone, so doctor’s false OK is S5 by the freeze, not an S4 regression | `beadloom-sfzs` |
| 531 | 2026-11-22 | medium | a Gemfile heredoc naming `gem "rspec"` renders `Tests: rspec`, and POM CDATA naming testng renders `Tests: junit, testng`; doctor confirms both phantom claims. Doctor was already wrong at the S4 base, but the false rendered lines are new, so this is an S4 regression | `beadloom-7kn9` |
| 530 | 2026-10-28 | low | a `python -m beadloom.services.cli doctor …` run prints nothing and exits 0 (the module has no `__main__` guard) and `python -m beadloom` refuses (no `__main__.py`); a silent exit 0 reads as a run with nothing to report — the `ycv8` dev agent's first `cmp` compared two empty files on it; S5 by the freeze, dev | `beadloom-mfrs` |
| 529 | 2026-10-28 | low | the CLAUDE.md project-info section names an unread manifest nowhere once a fact line stands (a `flow.yml` stack line, a version or a tests line): over a JSONC `package.json` with `flow.yml` declaring python the region is `- **Stack:** Python` alone and doctor has no row, where the same manifest without `flow.yml` gets #487's `could not read` sentence; the class of #478 in the renderer; S5 | `beadloom-26lh` |
| 527 | 2026-10-28 | low | the `ref_attestation.py` docstring on the closing line says it counts every row the check judged, the word #465 retired for a count that takes the unverified and exempt rows too; the `src/` docstrings and comments carrying 'judged' judged against the SPEC's one statement; the class of #389; S5 | `beadloom-q4y1` |
| 526 | 2026-10-28 | low | rule first (owner question 23): the composed test and review roles and templates state a coverage floor of 80% and the tech-writer role `Docs live under docs/domains/<domain>/…` for every project, a FSD composition included; prescriptions of the flow said in words, or facts read (`fail_under`, the docs root) and dropped where nothing is declared; S5 | `beadloom-vp0m` |
| 524 | 2026-10-28 | low | a `package.json` with a UTF-8 byte-order mark gives no project name (`None`, the folder's name used by `prime`, `init` and the CLAUDE.md heading) while the version reader reads `1.0.0` from the same file and npm reads `js-real`; one decode for the file; S5 | `beadloom-iky5` |
| 523 | 2026-10-28 | low | a static `[project] version` written as a TOML multi-line basic string (`version = """1.0.0"""`) reads `declares none in pyproject.toml, package.json or Cargo.toml` while hatchling and setuptools build `1.0.0`; the static reader is a line regex with no TOML parse (#479 call 7, #475's class); S5 | `beadloom-j98e` |
| 522 | 2026-10-28 | low | a `pyproject.toml` version with surrounding whitespace (` 1.0.0 `) is reported as `1.0.0` while setuptools refuses the build (`Invalid version: '.1.0.0.'`) and hatchling builds `1.0.0`; rule first: does Beadloom read the declared build backend; S5 | `beadloom-04tc` |
| 521 | 2026-10-28 | low | a `[package.version]` table header with `workspace = true` (TOML's third spelling of the inherited version) reads `declares none in … Cargo.toml` while the dotted and inline spellings are followed since #496; one rule over the three spellings; S5 | `beadloom-rowl` |
| 520 | 2026-10-28 | low | a workspace-only root `Cargo.toml` (`[workspace]` + `[workspace.package] version`, no `[package]`) reads `declares none in … Cargo.toml` in doctor's row and `found no … Cargo.toml` in the CLAUDE.md fallback; rule first: is the workspace's version the project's; S5 | `beadloom-zik0` |
| 519 | 2026-10-28 | low | `sync-check` row order follows `sync_state` insertion order and moves after a reindex or an attestation, so `cmp` across two index states fails with no change in content; rows ordered by a declared key, the SPEC naming it; S5 | `beadloom-aomx` |
| 518 | 2026-10-28 | low | two copies of the document-type rule: `change_detection.py`'s `rglob("*.md")` beside `doc_indexer.DOCUMENT_PATTERN` (#455); change detection reads the constant; S5 | `beadloom-mucg` |
| 517 | 2026-10-28 | low | `sync-check --porcelain` still names no declared document that has no row after #455 named them in the other three outputs; rule first: porcelain prints no count — does 'never dropped silently' reach it; S5 | `beadloom-zz2f` |
| 516 | 2026-10-28 | low | `sync-update <ref> --pair` refuses the project-relative spelling of a document while `sync-check`'s `[missing]` row spells its document project-relative and every other row docs-relative; one spelling rule across the rows and `--pair`; S5 | `beadloom-w7tn` |
| 515 | 2026-10-28 | medium | a composed file edited with its shipped template in one commit without recomposing (`coordinator.md`, `cd553f2a`) leaves its flow-manifest entry stale: `config-check` reads `in sync` and the next `setup-agentic-flow` skips the file as hand-edited (measured with a probe); the check names the mismatch, the Gate or hook names a staged composed file without its manifest entry — rule first; the ledger under the S4 freeze; S5 | `beadloom-wrst` |
| 514 | 2026-10-28 | low | the docs-audit leg prints `CLI surface unavailable — command count not audited` to stdout when called from a plain Python process (three times from the Gate's base run in a script; zero under `beadloom ci`) — a verdict a library writes to stdout instead of a row of its report; the ledger under the S4 freeze; S5 | `beadloom-8ycy` |
| 513 | 2026-10-28 | low | the pre-commit hook's active-sync rewrites the ACTIVE.md of a work item the commit does not name (BDL-084's `ryfg` cell while `5hp4` committed under BDL-083) and leaves it uncommitted in the tree, where `waves` counts it as owned by no bead; the hook reconciles the commit's own work item and names the others — rule first; the ledger under the S4 freeze; S5 | `beadloom-8etx` |
| 512 | 2026-10-27 | low | four shapes of the version reader measured beside the build backends and present at `940715cc` — a computed `__version__` read as `.`, a hatch `source = "code"` falling through to a setuptools pointer, `source = 1` read as `1.0.0`, a latin-1 module naming the encoding not the source — one bead over the reader's contract (BDL-084 leg 7); the ledger under the S4 freeze; S5 | `beadloom-50ns` |
| 511 | 2026-10-27 | high | the S4 slice of BDL-083 had no exit condition — every landing's mandatory population and findings created a new S4 bead (queue 4 → 13 after three review passes, 180 entries in nine days, six beads over one file in one day); six causes named; S4 frozen by membership on 2026-10-27, the shipped instrument («Стоп-линия», two sides) is work item BDL-084 | `beadloom-ba9w` |
| 510 | 2026-10-27 | low | `project_facts.py` grew from 761 to 1 014 lines in one day (#479–#502) and holds every manifest reader — split into one module per format behind the same public names, a move without behaviour change; the owner's agreement of 2026-10-27; S5 after `ze7s` | `beadloom-1dno` |
| 509 | 2026-10-27 | low | the root node's context bundle is 133 772 tokens (`beadloom status` at `753f7852`), more than one agent reads at once — the root split, a bundle-size rule in the graph lint; the owner's agreement of 2026-10-27; S5 | `beadloom-8h3o` |
| 508 | 2026-10-27 | low | a tool installed through pre-commit and configured only in `pyproject.toml` gets no CLAUDE.md line — `.pre-commit-config.yaml` read as a manifest, a configured-but-undeclared tool given its line with the source named; the owner's ruling on question 14; S5, first among the S5 reader beads | `beadloom-03px` |
| 507 | 2026-10-27 | low | a go.mod requirement marked `// indirect` supports a `**Tests:**` claim as a direct one does — a Tests claim by a direct requirement only, an indirect-only match INFO; the owner's ruling on question 12; S5 | `beadloom-rv3c` |
| 506 | 2026-10-27 | medium | doctor's test-framework sub-check reads OK for a claim naming any declared dependency (`**Tests:** click` reads `[ok]`) — one list of known test tools shared by the renderer and doctor, a declared-but-unknown tool INFO; the owner's ruling on question 10; S4 | `beadloom-7dsh` |
| 505 | 2026-10-27 | low | `owns` means two things: the pre-commit hook's `8 no node owns` over a node's SPEC and tests (scope-check: a call site) against `waves`'s `documents a node owns` — one definition in the scope-check SPEC, bound documents and tests owned; the owner's ruling on question 7; S5 | `beadloom-ayzi` |
| 504 | 2026-10-27 | low | `waves` does not say which bead of a `Serialised against running work:` row is the running one — the running bead marked in the row; the owner's ruling on question 3 (dgaq U5); S5 | `beadloom-nivo` |
| 503 | 2026-10-27 | medium | the version Beadloom reports from a `pyproject.toml` is the raw text, while the build normalises it by PEP 440 or fails on an invalid one — `__version__ = "1.0.0-rc1"` under a hatch `path` builds `1.0.0rc1` and Beadloom reports `1.0.0-rc1`; `__version__ = """1.0.0"""` makes hatch fail and Beadloom report `"`, rendered as `- **Current version:** "`; false numbers; S4, owner question 21 on in-house PEP 440 or a `packaging` dependency | `beadloom-uhbd` |
| 502 | 2026-10-27 | medium | under `[tool.hatch.version] source = "code"` hatch executes the module and Beadloom reads its first `__version__` statically — over `__version__ = "1.0.0"` then `__version__ = "2.0.0"` hatch builds `2.0.0` and Beadloom reports `1.0.0`; a false number; S4 | `beadloom-58j7` |
| 501 | 2026-10-27 | medium | a bare setuptools `attr = "VERSION"` is looked up at `src/VERSION/__init__.py` and `VERSION/__init__.py`, paths setuptools never reads (it reads the root `__init__.py` for the attribute) — the row `neither … exists` is true and names a lookup that cannot succeed; S5 pending owner question 20; S4 by the owner's ruling of 2026-10-27 (question 20) | `beadloom-ycv8` |
| 500 | 2026-10-27 | medium | under a hatch `path` the dynamic version reader reads the module by Beadloom's rule, not hatch's default pattern — over `VERSION = "1.0.0"` before `__version__ = "9.9.9"` hatch builds `1.0.0` and Beadloom reports `9.9.9`, over `__version__ = "v1.0.0"` hatch builds `1.0.0` and Beadloom reports `v1.0.0`, an annotated or indented `__version__` hatch cannot build is read as `1.0.0`; three false numbers in doctor's version row and the CLAUDE.md line; moved out of #498; S4 | `beadloom-9uia` |
| 499 | 2026-10-27 | low | `doc_sync/version_surface.py` carries a second `__version__` reader whose regex does not accept an annotated assignment, which the project-facts reader accepts since #495 — two readers of one line can disagree; by reading, not measured; S5 | `beadloom-mfzk` |
| 498 | 2026-10-27 | low | dynamic version sources Beadloom names but does not follow (hatch's default pattern reading `VERSION =`, a hatch `pattern`, pdm `source = "file"`, flit's module, setuptools `file:`) — every row true since #495; following them is a reader feature; S5, taken or roadmap by the owner's word | `beadloom-xslf` |
| 497 | 2026-10-27 | medium | the dynamic version reader reads the module's `__version__` whatever attribute the setuptools `attr:` names — over `attr = "app.VERSION"` with `__version__ = "9.9.9"` and `VERSION = "1.0.0"` the project's version is `9.9.9`, so doctor's version row compares the claim against a number the manifest never declared; S4 | `beadloom-acev` |
| 496 | 2026-10-27 | medium | a `Cargo.toml` whose version is inherited from the workspace (`version = { workspace = true }`, `version.workspace = true`) is reported as `Beadloom could not read Cargo.toml (version is not a string)`; the reader does not follow the inheritance to `[workspace.package].version`; S5 pending owner question 18; S4 by the owner's ruling of 2026-10-27 (question 18) | `beadloom-ihbb` |
| 495 | 2026-10-27 | medium | the version row reads `this project declares none in pyproject.toml, package.json or Cargo.toml` over a `pyproject.toml` that declares `dynamic = ["version"]` and a dynamic version Beadloom does not follow (a hatch path naming a missing file, `__version__ = 1`, a backend with no hatch or setuptools table); the class of #479 one step further; S4 | `beadloom-eeje` |
| 494 | 2026-10-27 | low | the doctor refusal `Error: database not found. Run beadloom reindex first.` carries no `measured by` suffix, unlike every other doctor verdict; the class of #374; S5 | `beadloom-4hwm` |
| 493 | 2026-10-27 | low | `beadloom doctor` dies in `open_db` with a raw traceback over a locked index, a zero-byte index file and an index missing the `annotations` column — no row, no closing line, `mgux`'s NOT_RUN rows never reach the CLI; S5 | `beadloom-pult` |
| 492 | 2026-10-27 | low | `beadloom doctor` opens the index with `open_db`, not the read-only opener, and rewrites a rollback-journal index (`journal_mode` delete → wal, sha256 changed) while reporting it clean; the class of #147; S5 | `beadloom-n4fe` |
| 491 | 2026-10-27 | medium | the project layer's README-pair paragraph says the flow documents are English set by `language: en` in `.beadloom/flow.yml`, a key this repository's `flow.yml` does not carry; hand-written prose carrying the sentence #489 removed from the rendered region; S4 rule first (owner question 17: reword, or write the key) | `beadloom-dx3h` |
| 490 | 2026-10-27 | medium | the Python STACK overlay states `uv`, `ruff (lint + format)` and `mypy --strict` as fixed text for every Python project; this repository's composed `templates.md` disagrees with its CLAUDE.md §0.1 (`ruff (lint)` since `4ddb5944`); S5 rule first (owner question 16), S4 if the rows are facts; rule (a) and S4 by the owner's ruling of 2026-10-27 (question 16) | `beadloom-w2dq` |
| 489 | 2026-10-27 | medium | the CLAUDE.md `doc-language` region says the language is set by `language: en` in `.beadloom/flow.yml` over a `flow.yml` with no `language:` key and over a project with no `flow.yml`; a rendered default named as the project's setting, the class of #183/#487/#488; S4 (a false word), dev | `beadloom-byad` |
| 488 | 2026-10-27 | medium | the CLAUDE.md linter and type-checking lines carry Beadloom's own toolchain choices as the project's: `[tool.mypy] strict = false` writes `mypy --strict`, a project that only lints writes `ruff (lint + format)`; the class of #183 (a fact computed about Beadloom rendered as the adopter's); S4 (a false word), dev | `beadloom-b0jl` |
| 487 | 2026-10-27 | medium | the CLAUDE.md fallback sentence says Beadloom found no `pyproject.toml`, `package.json` or `Cargo.toml` over a manifest that is present and was read (a pyproject declaring only `click`, no `flow.yml`); reached since #476 removed the false tool line that hid it; S4 (a false word), dev | `beadloom-y06r` |
| 486 | 2026-10-27 | low | where `clean-room` builds the room without `--at` is stated nowhere (cli.md and the wave-plan SPEC name `room-<bead>`, not its parent); measured: run from the bead's scratch directory with `--project <root>`, the room was built under TMPDIR, while two earlier beads' rooms landed under their scratch directories; S5 | `beadloom-o9te` |
| 485 | 2026-10-27 | low | `mypy --python-version 3.14 src/` reports two errors, `importlib.abc` has no attribute `Traversable` (`site/scaffold.py:62`, `pages_workflow.py:56`); 3.14 is not a declared room, so CI is green; S5 | `beadloom-ujhc` |
| 484 | 2026-10-27 | medium | the go.mod reader takes the lines of an `exclude (` or `replace (` block as requirements: `declared_dependency_names` returns `('excluded', 'old', 'real')`, so a claim naming an excluded module reads OK and CLAUDE.md names it; S4 (a false word and a false verdict), dev | `beadloom-fn16` |
| 483 | 2026-10-27 | low | `manifest_project_name` raises `UnicodeDecodeError` on a pyproject or Cargo.toml that is not UTF-8 (`b'caf\xe9'`); only its package.json branch catches the error; a crash where #478 taught the dependency readers to name the file unread; S5, dev | `beadloom-tiqr` |
| 482 | 2026-10-27 | medium | `manifest_project_name` takes the first `name =` line of any table as the project name: `[tool.custom] name` before `[project]` → `not-the-project`, `[[bin]] name` before `[package]` → `tool`; the CLAUDE.md heading and init's name carry it; S4 (a false word), dev | `beadloom-v3os` |
| 481 | 2026-10-27 | low | a Gradle `/*` or a POM `<!--` comment that never closes is read as text, so the names inside it count as declared (`(guava, junit-jupiter)`, `(junit, testng)` measured); a false verdict only over a file Gradle and Maven refuse; S5 pending the owner's rank, dev | `beadloom-t6bi` |
| 480 | 2026-10-27 | medium | a TOML table header with leading whitespace is not found: `declared_dependency_names` over `  [dev-dependencies]` (Cargo.toml) or `  [project.optional-dependencies]` (pyproject) returns `()`, so doctor reads `(declared: no dependency)` and a claim the indented group declares reads WARN over a valid manifest; S4 (a false word and a false verdict), dev | `beadloom-jdin` |
| 479 | 2026-10-27 | medium | the version check reads a `package.json` that does not parse as a project that declares no version: `CLAUDE.md claims version 1.0.0; this project declares none in pyproject.toml, package.json or Cargo.toml — not verified` over the commented manifest of #478, because `_package_json_version` returns `None` on a parse failure; the class of #478 in the version reader; S4 (a false word), dev | `beadloom-k33s` |
| 478 | 2026-10-26 | medium | a dependency manifest Beadloom cannot parse (a `package.json` holding a JSONC comment) reads as one that declares no dependency: `declared_dependency_names` returns `()` and doctor's row says `(declared: no dependency)`, where the SPEC's own INFO sentence `no dependency manifest Beadloom can read — not verified` names the case; S4 (a false word), dev | `beadloom-atvb` |
| 477 | 2026-10-26 | medium | three sentences of the doctor SPEC's Invariants and Constraints state behaviour the code does not have: `the connection checks (1 to 10) always execute` / `a failure in one check does not affect others` (a locked index raises out of the first check), `exactly one Check with Severity.OK` (five OK rows), `doctor before reindex will produce misleading results` (the CLI refuses, rc 1); S4 (false words), tech-writer | `beadloom-k2zt` |
| 476 | 2026-10-26 | medium | the CLAUDE.md renderer decides whether to write `Tests: pytest`, ruff and mypy by a substring of the whole manifest text (`"pytest" in dep_lower`, `claude_md.py` ~187–192) — the renderer-side twin of #473; the false line measured 2026-10-27 by `fn16`'s F1 (a go.mod excluding `example.com/pytest-shim` writes `- **Tests:** pytest`); S4 since then, dev, after #475 | `beadloom-cjwe` |
| 475 | 2026-10-26 | medium | a quoted string inside a TOML comment in a pyproject dependency array is read as a declared dependency by both readers — `declared_dependency_names` returns `('click', 'nose')` over `"click",  # replaces 'nose'`, so `**Tests:** nose` reads OK in doctor; the same class wrote the phantom `s` into CLAUDE.md (`beadloom-xx30`); S4 (a false verdict and a false word), dev, one TOML reader that skips comments | `beadloom-8xcv` |
| 474 | 2026-10-26 | medium | two documents state a severity the code no longer returns: `cli.md` 9 says the CLI sub-check reports OK `unconditionally` (INFO when no CLI group is registered), the doctor SPEC's scenario says a missing `symbols_hash` column `returns OK with skip message` (NOT_RUN since `mgux`); S4 (false words), tech-writer | `beadloom-28xs` |
| 473 | 2026-10-26 | medium | doctor's stack and test-framework sub-checks read OK for a claim the project does not declare — any word of three or more characters found as a substring anywhere in the manifest or `flow.yml` matches (`jest for this project` → OK via `[project]`); S4 (a false verdict), dev | `beadloom-geso` |
| 472 | 2026-10-26 | medium | the doctor SPEC describes the agent-instructions sub-checks as before #183: version claim `against beadloom.__version__` where the code reads the project's declared version, stack keywords `python`/`sqlite` where it checks the declared stack, `mentions pytest` where it checks the manifests, OK/WARNING only where INFO rows exist; S4 (false words), tech-writer | `beadloom-gw8l` |
| 471 | 2026-10-26 | low | one full verification run leaves 7–10 GB of virtual environments under its pytest basetemp (`room-N`, `gate-N`, `gate2-N`, ~330 MB each; `btyv-bt` 9.9G, `dgaq-bt` 8.3G) and nothing reclaims them; the `voo5` gate run died on ENOSPC and its hand-off was lost with the disk; the suite's footprint reduced, reclaiming a command, the skill names a pre-flight; S5 | `beadloom-w251` |
| 470 | 2026-10-26 | medium | the doctor SPEC counts its checks as seven plus an eighth (39), ten database checks (229, 321), seven OK rows or eight (354) against its own list of twelve; `doctor` closes on `11 check(s)` over the fixture; S4 (false numbers), tech-writer | `beadloom-anic` |
| 469 | 2026-10-26 | low | bd 1.0.4 `bd update "" …` resolves an empty id to the most recently updated bead and applies the change there (replaced `d5i5`'s notes, moved `nlop` to in_progress) while `bd show ""` refuses it as ambiguous; the skill names the hazard, `run_bd` refuses an empty id, reported upstream; S5 | `beadloom-doqm` |
| 468 | 2026-10-26 | low | `waves` holds a plan bead behind a running bead that is blocked BY it (`d5i5 | voo5 — blocked_by_bead: voo5`, `Wave 1: no bead of this plan`), an order no landing can satisfy; the plan bead takes wave 1 and the row names the anomaly; S5 pending the owner's rank | `beadloom-v57i` |
| 467 | 2026-10-26 | low | `ci-templates/action.yml` runs `sync-check --report 2>&1 \| tee` so stderr lands in the report the PR comment posts; the comment carries the report alone, stderr to the log; S5 | `beadloom-jleh` |
| 466 | 2026-10-26 | medium | the CLI reference (`cli.md` 447, 461), the doctor SPEC and the `[Unreleased]` CHANGELOG (1111, 1118) quote doctor's closing line as `10 check(s)` after `3x0f` added the eleventh (measured `11 check(s)`); the quotes read as measured; S4, tech-writer | `beadloom-voo5` |
| 465 | 2026-10-26 | medium | the `sync-check --report` note counts a `[not verified]` row as judged (`--ref unsure`: `the 1 row(s) the check judged` over `not checked: no baseline`; `7 judged` with one unverified row) and the SPEC states 'judged' two ways on one page; rule first on what 'judged' covers, then one count, the unverified rows named apart; S4 | `beadloom-x1dl` |
| 464 | 2026-10-26 | low | `docs/**/*.md` carry code spans wrapped across two lines (`docs/services/cli.md` 55/56, 81/82, 134/135, ~2160; the wave-plan SPEC 99/100, 606/607, 696/697, 776/777) while the rule against it lives only in the coordinator's launch prompts and is checked by nobody; a check over the docs names each wrapped span and the existing ones are joined; rule first on the leg; S5 | `beadloom-nyrq` |
| 463 | 2026-10-26 | low | `tests/test_cli_waves.py` models an epic as a bead that depends on its children, a shape 0 of 65 parents on this tracker have, so the test held a case bd never writes and did not catch #458; the fixture carries the `parent` field bd writes and shares `tests/support/work_item_census.py`; S5 | `beadloom-k4tw` |
| 462 | 2026-10-26 | low | `clean-room --carry <absolute path>` crashes with a `shutil.SameFileError` traceback instead of resolving a path under the project root or refusing one outside it by name; the help names no form; tek4 hand-off F2; S5 | `beadloom-ukt3` |
| 461 | 2026-10-26 | medium | the `sync-check --report` note under the status table says `the other verdicts count the 2 row(s) the check judged` two lines above `1 row(s) exempt by declaration, not judged`, so 'judged' means two things on one page; the note counts what the check read and names the exempt rows apart, one vocabulary with the closing sentence; tek4 hand-off F1, reproduced by the coordinator; S4 | `beadloom-b4ql` |
| 460 | 2026-10-26 | low | the surface-drift row names the watched set (`surface drift: watches=cli,graph,flow.yml`) and never the surface that moved, in the plain row, `--json` and `sync-update` alike, so the attestation it asks for cannot be read for; the row and the JSON name the moved surface, rule first on naming what moved in it; dgaq hand-off F1, measured by the coordinator; S5 | `beadloom-5l72` |
| 459 | 2026-10-26 | low | `bd ready --limit 0`, which the core and the coordinator skill call authoritative for what is launchable, lists the merge-slot bead and the open work item itself as ready P0 beads; the core's `bd ready` lines and the coordinator skill name the two rows that are never work, in the template; dgaq hand-off F3; S5 | `beadloom-otgz` |
| 458 | 2026-10-26 | medium | `waves` without `--parent` derives no work item for beads their parent holds by the tracker's parent-child edge (`no work item in this census contains every bead the plan was asked about`) and leaves the running work uncompared, while `--parent` reads that closure; through the blocker step it names a childless review bead the work item; candidates reached by the edges `--parent` reads, a bead with no closure never a work item; dgaq hand-off F2, re-measured by the coordinator on the live tracker; S4 | `beadloom-btyv` |
| 457 | 2026-10-25 | low | the Gate's ownership line `owned by beadloom-3x0f: 1 finding(s), by the files its commits changed` attributes to the bead a finding that holds on the commit's base too (`missing_sections: Features` on `domains/infrastructure/README.md`, absent at `a14872c2` and at `8d46c1de` alike), because the commit added two lines to that file; a finding present on the base is named apart from the bead's own, and the rule is the owner's to word before code | `beadloom-5hp4` (#400 is the same class; `beadloom-x5jx` closed 2026-10-26 as folded into it) |
| 456 | 2026-10-25 | low | the debt report and the TUI rule panel call `evaluate_all` directly, so the built-in `docs-inside-docs-dir` finding `lint` reports (#449) reaches neither: read from the code by the `3x0f` agent, not yet measured | `beadloom-flt2` |
| 455 | 2026-10-25 | medium | `sync-check` prints `declared_docs: 3` over 2 rows and names nowhere the entry the count holds and no row shows: the refused `../NOTES.md` (#449) and an accepted entry that is no document type (`docs: [x.txt]` with `docs/x.txt` on disk reads `declared_docs: 2` over 1 row, no row, no word; `doctor` names it since #449); human, `--json` and `--report` alike, measured at `8d46c1de`; S4 by the owner's ruling of 2026-10-27 (question 1) | `beadloom-gy2n` |
| 454 | 2026-10-25 | low | the MCP `mark_synced` result carries no row for the ref's own reference document while `sync-update <ref>` since #447 prints and judges it; the MCP result lists the same rows from `references_of`; m0eg hand-off F2 (read from the code); S5 | `beadloom-3ypm` |
| 453 | 2026-10-25 | medium | `beadloom waves` compares a plan's beads against a RUNNING bead differently from against each other: `waves 3x0f tek4` with m0eg running placed 3x0f beside it, `waves m0eg 3x0f` serialises the pair (`shared_node: axes-section`); a false 'may run beside' placement; one derivation and one comparison; measured by the coordinator; S4 | `beadloom-dgaq` |
| 452 | 2026-10-25 | low | under `git commit --only` the hook's `active-sync --stage` re-stages the reconciled ACTIVE.md into the temporary index only; the real index keeps the pre-reconciliation text and shows `M ` after the commit, a later plain commit would revert the reconciliation, the hook says nothing; the hook updates the real index too or names the state; m0eg hand-off F1, measured; S5 | `beadloom-nu03` |
| 451 | 2026-10-25 | low | `beadloom waves` knows the focus document as a shared medium but not `CHANGELOG.md`, which every fix bead writes and no node owns; two beads placed in parallel edit it in one tree and the second `commit --only` carries the first's hunk; a `changelog` medium with the row-per-bead or coordinator-lands rule; seen by the coordinator at `2f99ca11`; S5 | `beadloom-q2oh` |
| 450 | 2026-10-25 | medium | `sync-check --report` says `All documentation … is up to date.` over an exempt row whose own line reads `not checked`; the owner's ruling on i72n call 3: 'up to date' is said of the judged (ok) rows only and names the exempt rows it did not judge, an explicit line over zero judged rows (#440 folded in), one rule with `sync-update`; re-measured; S4 | `beadloom-tek4` |
| 449 | 2026-10-25 | medium | a graph `docs:` entry pointing outside the docs directory (`../NOTES.md`) produces no sync-check row, no doctor word and no error while `declared_docs` counts it, and doctor says `no doc linked` of a node declaring two; `README.md` → `docs/README.md` missing is the SPEC's docs-relative rule; f4ij hand-off F3, measured; the owner ruled 2026-10-25: documents live inside `docs_dir` (default `docs/`, configurable), an entry outside it is refused by name at reindex, doctor and lint; S4 | `beadloom-3x0f` |
| 448 | 2026-10-25 | low | two feature files share one scenario name (`a node reached through code edges only counts zero test edges and has no such heading`: context-oracle/why line 25, services/tui line 44), the only duplicate across 991 Scenario lines; one renamed to say its surface; the measured example of #406; f4ij hand-off F1; S5 | `beadloom-z79o` |
| 447 | 2026-10-25 | medium | `sync-update <ref>` (interactive) prints `All docs for <ref> are up to date.` while the ref's own declared document carries a `watches` marker and has drifted, and prints no row for it; `--check` drops the row too; the ref's own reference rows printed and judged by `CheckPopulation.references_of` (#445); f4ij hand-off F2, measured; S4 | `beadloom-m0eg` |
| 446 | 2026-10-25 | low | bd 1.0.4 stages `.beads/issues.jsonl` by itself after a mutation (`bd comments add` alone moved it from ` M` to `M `), so the project layer's 'bd rewrites the export' understates it and a role agent's plain `git commit` would carry the export; the project layer and the pre-commit hook name the staging, the hook says when a commit carries the export beside other paths; i72n hand-off F2, bisected by the coordinator; S5 | `beadloom-8rth` |
| 445 | 2026-10-25 | medium | a narrowed `--report --ref <ref>` closes `All documentation of <ref> is up to date.` while the same report lists the ref's own declared document under `surface_drift` (it carries a `watches` marker, so it is a reference document too); a reference row whose document the ref declares withholds the ref's sentence; i72n hand-off F1, measured by the coordinator; S4 | `beadloom-f4ij` |
| 444 | 2026-10-25 | low | `POPULATION_STATUSES` and `VERDICTS_WORST_FIRST` are two copies of the seven-verdict list in two orders; `_unchecked_line` imports inside the function for a monkeypatch; one tuple derived from the other, the import at module level; d5i5 pass 2 Minor 3 + Nitpick 5; S5 | `beadloom-81s8` |
| 443 | 2026-10-25 | low | `sync-update <ref> --check` over a not-checked node prints the closing line alone and drops the `[warn] … (not checked: …)` row `sync-check --ref` prints; the check mode prints the ref's unchecked rows through `_unchecked_line`; d5i5 pass 2 Minor 2; S5 | `beadloom-11i1` |
| 442 | 2026-10-25 | medium | a narrowed `--report --ref <ref>` closes with `All documentation is up to date.` over one ref's rows while the project exits 2, and withholds it over the project's reference drift — a sentence naming neither population; the words from `CheckPopulation`; d5i5 pass 2 Major 1 (+ Nitpick 4); S4 | `beadloom-i72n` |
| 441 | 2026-10-25 | low | README.ru.md's 'отметка свежести' undersells the badge, which since S4 reads stale, incomplete, not checked, code missing; the Russian sentence names the badge's verdicts, README.md follows; the owner's ruling; S5 tech-writer, after #438 | `beadloom-ngt9` |
| 440 | 2026-10-25 | low | `sync-check --report` over zero rows withholds 'up to date' (#419 call 6) and prints nothing in its place; an explicit 'No pair read … nothing judged' line from the closing-line object; the owner's ruling; S5 | `beadloom-ea6c` → folded into #450 `beadloom-tek4` |
| 439 | 2026-10-25 | low | `sync-check --json`'s `scope` is a string the consumer splits (`ref:<id>+staged`); while unreleased it becomes an object `{ref, staged}`; the owner's ruling on #412 calls 1–2; S5, before the next release | `beadloom-hux5` |
| 438 | 2026-10-25 | medium | the site badge calls a document whose node declares no source path `reference` while `sync-check` prints 'not checked: the node declares no source path' — a false word (#409 call 5); the badge prints sync-check's sentence through one path; S4-ranked, placed first after `ze7s` by the owner | `beadloom-uoyf` |
| 437 | 2026-10-25 | medium | `sync-update <ref> --check` exits 0 over a missing or stale pair where `sync-check` exits 2 (Q2); the check mode returns sync-check's codes; the owner's ruling; S5 | `beadloom-5x5o` |
| 436 | 2026-10-25 | medium | a pair whose document and code both changed reads `[ok]` after a check and a reindex with no attestation (Q1, 597t call 3); the reindex keeps the code baseline when the code also moved, so the pair stays stale until attested; the owner's ruling; S5 | `beadloom-5umo` |
| 435 | 2026-10-25 | low | `beadloom clean-room` builds and records a room but has no form that removes one, so rooms with their own `.venv` (32, about 10 GB) outlive their beads when an agent's `rm` is denied or skipped; `clean-room <bead> --remove` over its own record only, `clean-room prune` over closed beads with a counted line, the dev hand-off names the removal; the owner's ruling; S5 | `beadloom-iy7i` |
| 434 | 2026-10-25 | low | `sync-update <reference document> --check` prints the reference row alone — no closing line, no population, no instrument clause — and exits 0; the check closes with a line naming what it read and the instrument; S5 | `beadloom-18hp` |
| 433 | 2026-10-25 | low | `sync-update <ref> --yes` and the interactive mode over a ref with no pair print sentences of their own without the instrument, while `--check` now prints the counted lead (#420); the owner's rule: the counted closing line over zero rows, or the sentence kept and named as the exception; S5, rule-first | `beadloom-22i0` |
| 432 | 2026-10-25 | low | `test_the_hint_names_the_projects_sources_package_tests_and_interpreter` fails whenever pytest's basetemp path contains the word `beadloom`: its assertion scans every hint line, and the room's path is one of them; the assertion reads the hint's words apart from the paths it was given; S5 | `beadloom-fnoc` |
| 431 | 2026-10-25 | low | `test_a_step_the_suite_no_longer_implements_reddens_the_run` failed once in a suite part on the shared tree with a truncated collateral list and passed alone, on the re-run and in two other rooms; the shared state is found and removed, the list untruncated; S5 | `beadloom-rzpw` |
| 430 | 2026-10-25 | low | the shipped GitLab template's `allow_failure: true` turns sync-check's exit 1 (could not judge) into the same warning as exit 2 (stale or missing), while #426's action fails the check on exit 1 whatever `fail-on-stale` says; `allow_failure: exit_codes: [2]` or advisory-both — the owner's word; S5 | `beadloom-uiwv` |
| 429 | 2026-10-25 | low | the shipped GitLab template's comment line runs `curl` and `jq` before the check, so with `BEADLOOM_COMMENT=true` on an image without them the job ends 127 at the comment and the check never runs (measured with a fake PATH; the image itself not measured); the comment names a missing tool and the check runs regardless; S5 | `beadloom-y0yb` |
| 428 | 2026-10-25 | low | no graph node owns `ci-templates/`, so the shipped action and GitLab template have no document pair, no scenario binds to them and #426's test is a self-check; a node declares them with a document stating what each step and input does; S5 | `beadloom-229x` |
| 427 | 2026-10-25 | low | the CI guide's `fail-on-stale` row, its `allow_failure: false … when docs are stale` sentence and its step table say 'stale' where the action and the Gate also fail over a missing pair; the guide states what each step and input does over every blocking verdict; S5 tech-writer, after #426 | `beadloom-uxpr` |
| 426 | 2026-10-25 | high | the shipped GitHub action's sync-check step echoes `exit_code=$?` after `beadloom sync-check --porcelain` under `shell: bash`, whose `-e` ends the step at exit 2 before the echo — measured: an empty `$GITHUB_OUTPUT` and step rc 2; `fail-on-stale: false` (the default) cannot keep a stale or missing pair green, the fail step never runs, the report comment is never posted; the step records the code on every exit and the action does what its inputs say; S4 | `beadloom-7sdl` |
| 425 | 2026-10-25 | medium | `sync-check --report` never shows the reference-document rows (surface drift), so it can print 'All documentation is up to date.' beside a drifted reference document the plain run reports; the report counts and lists them in sync-check's words and 'up to date' needs them clean too; read from the code — the bead measures first; S4 | `beadloom-rrx9` |
| 424 | 2026-10-25 | medium | the CI guide says `sync-check` exit 0 means 'all documentation is up to date' and exit 2 'stale documentation found', while 0 also covers unverified, incomplete, doc_changed, exempt and unchecked rows and 2 is also returned over a missing pair; the guide states what each code covers in sync-check's words; S4W4 tech-writer, docs only | `beadloom-p6d4` |
| 423 | 2026-10-25 | medium | `sync-check --since <ref>` reads a pair whose code file is absent at the ref and in the tree as `ok`, so a missing pair is fresh to the since mode; the since mode reports the pair's own verdict or names the verdicts it does not read — the owner's word, beside #407 and #408; S5, re-rank to S4 open | `beadloom-i12i` |
| 422 | 2026-10-25 | low | the doc-sync README's sync-check flag table has no `--staged` row, the flag the pre-commit hook runs; the table gains the row, read against the hook template; S5 tech-writer, docs only | `beadloom-te4y` |
| 421 | 2026-10-25 | low | `sync-check --ref` and `--staged` narrow the pairs but not the reference rows, and `--staged` not the unchecked rows, so a narrowed summary counts the project's references, surface drift and unchecked documents beside a narrowed total; narrow them or label them as the project's — the owner's word; S5, re-rank to S4 open | `beadloom-zmty` |
| 420 | 2026-10-25 | low | a narrowed sync-check run that matches no pair prints `No sync pairs found` without the ref or the staging, and only when the project declares no reference documents (a reference-bearing project prints `Sync check of <ref>: 0 row(s)`); the empty case prints its lead from the same `CheckPopulation`; S4 | `beadloom-tnyn` |
| 419 | 2026-10-25 | medium | `sync-check --report` prints 'All documentation is up to date.' over a missing pair and its status table counts only ok, stale and doc_changed under a heading that names no population; one row per verdict in sync-check's order, 'up to date' only when every row is ok or exempt, the heading names the population; S4 | `beadloom-qi3l` |
| 418 | 2026-10-24 | low | the Gate's room line names the extra `all` in a worktree synced with six named extras and never with `all` (`extras all+dev+graphql+languages+mutation+tui+watch`); the line states how it derived the extras, or names only the ones it can tell apart; S5 | `beadloom-2o6m` |
| 417 | 2026-10-24 | medium | the doctor, watcher and search SPECs are paired with no file: each node's declared source file carries `# beadloom:domain=<container>` and another file is annotated for the node, so `_code_files_of` gives the node's own file to the container and `sync-check` never reports the SPEC stale when that file changes; declared source or annotation — the owner's word; S5, re-rank to S4 open | `beadloom-enyd` |
| 416 | 2026-10-24 | low | the CHANGELOG's #390 entry states the badge order without `unchecked` after #409 placed it, under the same unreleased version; the entry states the order as shipped and names the #409 entry; S4W3 tech-writer, CHANGELOG.md only | `beadloom-mtmh` |
| 415 | 2026-10-24 | low | the scenario 'a leg installing different extras is not entered and says which' fails in any environment that installs the `search` extra (`uv sync --all-extras`) and reddens five simulated rooms; the scenario builds the extras it compares or skips by name; S5 | `beadloom-s39m` |
| 414 | 2026-10-24 | low | `doc_sync/engine.py` is about 1924 lines after #409 moved the not-checked sentence table beside `find_unchecked_doc_nodes`; the not-checked family becomes a module of its own, no output change; S5, after `ze7s` | `beadloom-03ba` |
| 413 | 2026-10-24 | medium | the portal badge's coverage figure counts only `*.py` files directly in the node's source directory and reads 100% when it finds none, so a non-Python, nested or empty node reads 'coverage 100%'; the figure counts the files the index holds, names its population, and is omitted with the reason when none; S4 | `beadloom-ect0` |
| 412 | 2026-10-24 | low | `sync-check --ref <ref>` and `--staged` narrow the rows their line counts but keep the lead `Sync check:` that names no ref and report the project's untracked-check reach unlabelled — the #410 sentence on another command; the narrowed line names what it counted and labels the reach as the project's through #410's function; S4 | `beadloom-vb4b` |
| 411 | 2026-10-24 | low | one site build builds the published docs twice (`_published_doc_slugs` and the page build), each run writing the observed hashes to the index and reading the section requirements; built once and handed to both readers; predates #390; S5 | `beadloom-5odo` |
| 410 | 2026-10-24 | low | a per-ref closing line of `sync-update` counts one ref's rows and then reports the project's untracked-check reach in the same sentence unlabelled (`Sync check of gone: 1 row(s) …; untracked check read: 6 file(s) under 7 source(s)`); the reach clause names its population; S4 (d5i5 Minor 2) | `beadloom-3z7d` |
| 409 | 2026-10-24 | medium | the portal's published-docs badge calls a document whose node declares a source with no indexed code under it 'reference — not tied to a code symbol' while `sync-check` prints `[warn] … (not checked: …)` for it — the badge never reads `find_unchecked_doc_nodes`; the badge names it in sync-check's words under the #390 ruling; S4 (d5i5 Major 1) | `beadloom-ndzb` |
| 408 | 2026-10-24 | low | `sync-check --since` reads no document shape, so a required section lost in the range reads fresh in the one mode CI runs; the choice is named in code (`RUNS_WITHOUT_SECTION_REQUIREMENTS`) and not in the summary line — whether the mode reads the requirements is the owner's word; S5 | `beadloom-i8r7` |
| 407 | 2026-10-24 | medium | the wave plan's doc-baseline check passes over a `missing` pair that `beadloom sync-check` fails on with exit 2, so a wave can be planned over a baseline the Gate refuses; since `9d5110f4` the detail names the row — whether it fails the check is the owner's word; S5, re-rank to S4 open | `beadloom-hd94` |
| 406 | 2026-10-24 | low | two scenarios with the same name in different feature files collapse into one test under pytest-bdd, and the scenario-binding self-check fails on a count (959 against 960) with no word about the cause; the check names the colliding scenarios; S5 | `beadloom-du14` |
| 405 | 2026-10-24 | medium | `mark_synced_by_ref` has no caller in `src/` and attests every pair of a ref, `missing` included, so any future caller brings the #399 crash back; retired or made to refuse a missing pair by name — the owner's word; S5 | `beadloom-gjo0` |
| 404 | 2026-10-24 | low | the MCP tool listing still describes `mark_synced` as 'Mark doc-code pair as synchronized' while the tool attests only stale and unverified pairs and names the rest; the sentence states what the tool does, held by test; S5 | `beadloom-6zpt` |
| 403 | 2026-10-24 | medium | the MCP `mark_synced` tool attests through `mark_synced_by_ref` with no scope: it raises `IntegrityError` over a `missing` pair and attests `exempt` and `doc_changed` pairs as current, against the #395 rule the CLI now follows; the tool reads and attests through the CLI's reader and attesting function | `beadloom-9xb1` |
| 402 | 2026-10-24 | low | `build_published_docs` reads the hardcoded `project_root / 'docs'` while the engine resolves the documentation folder through `resolve_docs_dir`, so a project whose documents live elsewhere gets a portal with no published pages and is still checked; S5 | `beadloom-nlop` |
| 401 | 2026-10-24 | medium | surface drift is invisible to a fresh index: a worktree or CI run that reindexes from nothing records the current surface as the baseline, so the Gate on the PR can never fail on a document whose watched surface moved — seven drift rows on the shared tree after `ky4s`, none in its Gate worktree; the rule awaits the owner; S5 | `beadloom-0qkv` |
| 400 | 2026-10-24 | medium | the Gate's ownership report attributes a lint warning that existed before the commit (`features-have-bound-tests` on `doc-shape`) to the bead that edited the node's SPEC — a finding's owner is the commit that introduced it, or the report says it predates the bead; the rule awaits the owner; S5; rule (a) and S4 by the owner's ruling of 2026-10-27 (question 2) | `beadloom-5hp4` |
| 399 | 2026-10-24 | medium | `sync-update <ref> --yes`, and its `--pair`/`--code` forms, over a pair whose code file is gone crash with `sqlite3.IntegrityError` (NOT NULL `sync_state.code_hash_at_sync`), rc 1, empty stdout — the same on 9.0.0; `beadloom-y1ew` (BDL-076) held the `--pair` form; the fix is #395's rule (a `missing` pair is named, not attested) | `beadloom-y1ew` |
| 398 | 2026-10-24 | low | `services/commands/docsync.py` is about 1870 lines holding four commands, the row formatter and the attesting logic — a cohesion smell beside `oew7`; S5 | `beadloom-s5kx` |
| 397 | 2026-10-24 | low | the docs say `sync-update --check` 'never writes' while its pair path records the check's result in `sync_state` and commits, as `sync-check` does; the owner chooses which side moves; S5 | `beadloom-nuoc` |
| 396 | 2026-10-24 | medium | `waves` calls `check_sync` without `section_requirements`, so an `incomplete` pair is fresh to it, and no list names the callers that skip the requirements on purpose — the same omission #390 found in the badge; every caller passes them or is named, a test holds the list | `beadloom-xr2i` |
| 395 | 2026-10-24 | medium | `sync-update`'s attesting modes judge by `stale` alone: the interactive run says 'All docs for <ref> are up to date.' over a `missing`, `unverified`, `exempt`, `doc_changed` or `incomplete` pair; `--all --yes` never reaches a ref whose only bad pair is `missing` and closes 'no pair is still stale' with that Gate-blocking pair left; the attesting paths pass no section requirements; the owner's rule given 2026-10-24 | `beadloom-pnpr` |
| 365 | 2026-10-20 | medium | a contract's unknown key (`body_from`) is indexed and exported without a word, so a producer that points at an AsyncAPI document federates `CONFIRMED` over a body nobody read | `beadloom-xvjf` |
| 364 | 2026-10-20 | low | `init --mode import` names the domains it imports after the document file (`readme`, `readme-domain`) instead of the directory the document describes | `beadloom-ix7o` |
| 363 | 2026-10-20 | medium | `init --bootstrap` exits 0 while it prints that `ci` will fail its lint step on the graph it leaves | `beadloom-dw74` |
| 362 | 2026-10-20 | medium | `doctor` reports no stale sync entry while `sync-check` on the same tree reports two stale pairs | `beadloom-r9t5` |
| 361 | 2026-10-20 | medium | `sync-check` is not idempotent after a code and document edit: the first run records the document edit and judges before it, so it reads a false stale that the second run clears | `beadloom-zl7e` |
| 360 | 2026-10-20 | medium | after the Gate's `reindex` step crashes, `sync-check` reads `PASS` over 0 pairs: a step whose input a crashed step did not produce reports a verdict over nothing | `beadloom-q2kh` |
| 359 | 2026-10-20 | medium | `clean-room --at` inside a foreign git work tree builds the room without a warning, and its "carries no .git" line is false of what git sees there | `beadloom-q5sg` |
| 358 | 2026-10-20 | medium | `ci`'s ownership block lists the merge-slot bead among the claimed beads while a neighbour holds the landing lock | `beadloom-of49` |
| 357 | 2026-10-19 | high | the hooks `install-hooks` writes never run on a repository `bd init` initialised: bd 1.0.4 sets `core.hooksPath=.beads/hooks` while `install-hooks` writes `.git/hooks`, so the pre-commit checks and the pre-push Gate are silent there and a push goes through with the hook installed | `beadloom-ba9w.23` |
| 356 | 2026-10-19 | high | `setup-agentic-flow --tool cursor` writes the five role files and a 17-line rules stub and no core, no project layer and no commands, so an agent on Cursor runs the flow with no DoD, no tracker discipline and no epic-closure duties; `setup-mcp` writes one machine's absolute path | `beadloom-ujm0` |
| 355 | 2026-10-19 | medium | the branch-to-work-item binding reads `features/<KEY>` exactly, so a work item that ships in several pull requests (one branch per slice, `features/BDL-083-S2`) loses its declared axes, its focus document and the scope check on every branch but the first | `beadloom-bdnv` |
| 351 | 2026-10-18 | medium | `init --yes` on a monorepo with `backend/` and `frontend/` under `scan_paths` writes nodes for the frontend only; the Python backend under its own `pyproject.toml` gets no node and no preset | `beadloom-cn29` |
| 350 | 2026-10-18 | low | `ctx --json` reports `framework: "jest"` for vitest spec files; the count is right and the name is wrong | `beadloom-ogku` |
| 349 | 2026-10-18 | low | a one-line edit in a spec file beside the code marks the node's document stale (`hash_changed`), and `sync-update --pair` re-attests 26 pairs to clear one test | `beadloom-fvi6` |
| 348 | 2026-10-18 | medium | incremental `reindex` creates no pair for a new spec file in a node's directory: `sync-check` says `untracked_files`, the hint sends the author to annotations, and only `reindex --full` clears it | `beadloom-js85` |
| 347 | 2026-10-18 | medium | `untracked_files` is reported for a file that has its own node: a nested node's `source:` inside the parent's directory marks all the parent's pairs stale | `beadloom-su66` |
| 346 | 2026-10-18 | medium | `symbols_changed` and `sibling_symbols_changed` survive the document edit they ask for: 62 pairs stay stale after the docs were updated, and the output does not say that only re-attestation clears them or which symbols changed | `beadloom-qvmp` |
| 345 | 2026-10-18 | low | docs-quality `section-not-in-use` reports an `Acceptance Criteria (overall)` section present in 0 of 1 PRD while the PRD holds it | `beadloom-2ryw` |
| 344 | 2026-10-18 | medium | `review-brief` for an epic's review bead prints `DECLARED SCOPE: none`, every file `OUTSIDE` and `0 document(s)` while the epic holds PRD, RFC and PLAN, over a base of 596 files against trunk | `beadloom-rehc` |
| 343 | 2026-10-18 | low | `snapshot compare` takes integers only, while `snapshot list` prints labels (`stage-1`, `wave-12`) | `beadloom-nbsf` |
| 342 | 2026-10-18 | medium | an annotated module pairs with the documents of two nodes: the annotation decides the pair, the enclosing `source:` directory keeps the ownership and the edges | `beadloom-kela` |
| 341 | 2026-10-18 | low | `forbid_import.from` is one fnmatch glob with no tag matcher: a layer-wide ban needs one rule per domain per library, and the inert copies are indistinguishable from a glob typo | `beadloom-rhfo` |
| 340 | 2026-10-18 | medium | the node matcher in `require` reads one `kind`; a list is not parsed, so `has_edge_to: {{ kind: [domain, feature, service] }}` cannot be written and the rule degrades to `has_edge_to: {{}}` | `beadloom-5v10` |
| 339 | 2026-10-18 | high | test-mirror resolution lets a deeper root with the same subpackage win: `backend/tests/unit/digest/test_sections.py` binds to `application/digest/sections.py`, not `digest/sections.py`, and nothing says two roots resolved | `beadloom-5xrz` |
| 338 | 2026-10-18 | medium | a spec file beside the code is indexed as code: its import becomes a `depends_on` edge, `fsd-layers` judges a test's import as the module's, and the graph cannot tell a test edge from a code edge | `beadloom-rq15` |
| 337 | 2026-10-18 | medium | a `@node:` tag in a `.feature` file outside the scenario rules' glob is read by nobody: `ctx` shows no scenario, and one steps file for all scenarios binds to one node | `beadloom-wk6l` |
| 336 | 2026-10-18 | low | `scope-check` reads only the table under `## Axes` with known axis names, so nodes the epic itself creates have no row form until the first wave lands and `impact` can see them | `beadloom-xe1f` |
| 325 | 2026-10-14 | high | a project root below the git root is not refused: `install-hooks` fails on a path, the hook bodies run without the project, and `sync-check --since` passes over two empty sides | `beadloom-o71o` |
| 324 | 2026-10-13 | low | the `init` wizard cancelled at the graph review re-indexes and takes the verdict, and does not print the line naming the code no installed parser read | `beadloom-1vy3` |
| 323 | 2026-10-13 | medium | an `@x` API inside a slice group has no form both linters accept: Beadloom reads `invoice/@x/receipt`, Steiger reads `invoice/@x/payment/receipt/index` | `beadloom-ben1` |
| 321 | 2026-10-11 | medium | the CI workflow holds a write token on every job, the self-hosted tech-writer job runs the PR branch's code with no same-repository condition, and fork runs need approval only from first-time contributors | `beadloom-dlb6` |
| 320 | 2026-10-11 | low | `bfs_subgraph` records an edge before the `max_nodes` check, so a bundle's edges can name a node its `nodes` does not hold | `beadloom-ba9w.15` |
| 319 | 2026-10-11 | medium | `ctx` has no token budget; chunks are capped by count, ordered by section type rather than by the focus node, and cut among ties in no promised order | `beadloom-ba9w.14` |
| 317 | 2026-10-11 | high | `ctx` surfaces 2 of the 17 rule types and the Markdown output none; its matcher reads `ref_id` and `kind` while the linter's reads `exclude`, `tag` and `tag_prefix` | `beadloom-ba9w.12` |
| 316 | 2026-10-11 | medium | a `## Axes` section written as `###` subsections reads as zero rows, and the commit gate then calls every owned path outside the approval | `beadloom-zuby` |
| 314 | 2026-10-10 | medium | `write_text_atomic` and `write_yaml_atomic` leave every file they write at mode 0600, so a 0644 file edited by `init` becomes owner-only and `rules.yml` is born unreadable to the group | `beadloom-ba9w.6` |
| 312 | 2026-10-10 | medium | a rule-level `scope:` is read only by `layers` rules and accepted without a word on every other rule type — a setting that looks configured and does nothing | `beadloom-ba9w.4` |
| 310 | 2026-10-10 | low | a verdict-room scenario assumes the run lacks the `search` extra, so `--all-extras` turns 8 tests red with one cause | `beadloom-ba9w.2` |
| 309 | 2026-10-10 | low | the reference-parser self-check hands gherkin's `TokenScanner` a path where it takes text, so it breaks on gherkin >= 30 | `beadloom-ba9w.3` |
| 308 | 2026-10-08 | medium | active-sync reconciles the bead table and leaves ACTIVE.md's header, 'Current bead' and checklist stale when the work item ships | `beadloom-cnty` |
| 302 | 2026-09-14 | medium | `review-brief` and `waves` take their subject from the checkout | `beadloom-ohu6` |
| 301 | 2026-09-14 | medium | a release's own "verified on the published wheel" sentences fail the Gate on the next version bump, and the suppression that excuses them is file-wide | `beadloom-y3qu` |
| 299 | 2026-09-13 | low | `issue-number allocate` accepts an empty holder and writes a claim that names nobody, and `check` reports it clean | `beadloom-l5jb` |
| 297 | 2026-09-13 | medium | `beadloom review-brief --release` keeps withholding when the verdict lives on a separate review bead, and `bd show` defeats the withholding anyway | `beadloom-6rfz` |
| 295 | 2026-09-12 | low | a node whose `extra.tags` is a truthy non-iterable fails every tag question in the run, and the indexer wrote it without complaint | `beadloom-efcb` |
| 294 | 2026-09-12 | low | `loader.get_node_tags` raises a bare `AttributeError` on a malformed `nodes.extra`, and disagrees with the batch reader beside it on four measured... | `beadloom-ui47` |
| 292 | 2026-09-12 | low | the TUI lint panel branches on a severity the rule vocabulary does not contain, so its warning count is always zero | `beadloom-vu0a` |
| 291 | 2026-09-12 | medium | the debt report reads `rules.yml` from two paths, and the product writes it to a third | `beadloom-is2z` |
| 287 | 2026-09-12 | medium | a `.beadloom/config.yml` that cannot be read crashes `beadloom ci` with a traceback instead of a verdict | `beadloom-f016` |
| 280 | 2026-09-10 | medium | a room's `locale` dimension is the TEXT codec, and a run has a second one it never reports | `beadloom-wrkj` |
| 279 | 2026-09-10 | medium | `sync-update --yes --all` re-baselines the reference documents' SURFACE as well as the stale refs, and its help names only the second population | `beadloom-4wps` |
| 278 | 2026-09-10 | medium | `setup-agentic-flow` writes `.claude/CLAUDE.md` and the four slash commands into a project whose flow declares `cursor` alone | `beadloom-nxiy` |
| 277 | 2026-09-09 | low | the orphan check's role population is the manifest and its tool population is a constant, and only the first is stated | `beadloom-94ow` |
| 275 | 2026-09-09 | medium | a bead qualifies as a work item by depending on the plan, so a one-bead plan is held against the bead that blocks on it | `beadloom-jd2g` (closed 2026-10-26, fixed by `beadloom-btyv` at `7de551c8` under #458) |
| 273 | 2026-09-09 | medium | a clean room states the CAUSE of its missing freshness baseline and never the population, and about forty verdicts in one epic were read as green o... | `beadloom-3bzw` |
| 272 | 2026-09-09 | medium | the `focus-document` medium reads the first cell of every table row in the file, so its population is neither the bead table nor the bead column | `beadloom-v0z5` |
| 271 | 2026-09-09 | high | a ledger file the claim reader drops is a free number, so the allocator hands out a number two writers then hold | `beadloom-jkiy` |
| 269 | 2026-09-09 | medium | a one-hyphen alignment row is valid GitHub Flavored Markdown and reaches the approved-node list as an axis named `-` | `beadloom-5e8r` |
| 268 | 2026-09-09 | medium | two readers of one markdown table row, and the component lifted so a third could not be wrong is one of them | `beadloom-5e8r` |
| 263 | 2026-09-09 | medium | the codec sweep's vocabulary is a list of call names, so a decoding call it has never seen reads as no call at all | `beadloom-262q` |
| 260 | 2026-09-09 | medium | `ACTIVE.md` is a shared write, and the property that makes it impossible is one writer per file | `beadloom-76fp` |
| 257 | 2026-09-08 | high | `waves` derived two beads' scopes as disjoint while one document belonged to both, and the landing lock ordered the commits it could not order the... | `beadloom-velh` |
| 246 | 2026-09-04 | medium | a declared mutation target that no run ever covers passes every green Gate, and the one command that would say so is silenced by the flag its only... | `beadloom-58yp` |
| 242 | 2026-09-04 | low | the launch context a subagent receives carries a `git status` snapshot that is stale by construction, and one agent published from it | `beadloom-f3gl` |
| 232 | 2026-09-03 | medium | `waves` plans from an authored `refs:` line, so two beads editing one document read as independent | `beadloom-velh` |
| 230 | 2026-09-03 | medium | a branch whose name carries a suffix after the work-item key names no work item | `beadloom-bdnv` |
| 229 | 2026-09-03 | medium | the brief sends the reviewer to the tracker export and does not name it as a channel | `beadloom-qil0` |
| 225 | 2026-09-03 | high | `impact` under-reports on `src/<one package>` beside code outside src/ | `beadloom-f7kb` |
| 224 | 2026-09-02 | high | a new test file landing on an existing path deletes its scenarios and the suite goes GREEN over the wreckage | `beadloom-hdky` |
| 223 | 2026-09-02 | low | 102 planning documents depart from the shape their peers keep | `beadloom-l27n` |
| 222 | 2026-09-02 | low | The independent cross-check states and computes an attribution rule the implementation stopped using | `beadloom-tgo8` |
| 221 | 2026-09-02 | medium | Attribution keys on the whole node, so annotating a node makes its neighbour's failure read as ours | `beadloom-0mb5` |
| 220 | 2026-09-02 | high | `init` still tracebacks on a graph file it cannot handle | `beadloom-l22o` |
| 218 | 2026-09-02 | high | `init` holds three hand-written step sequences and no artifact states what the sequence is | `beadloom-6i5q` |
| 217 | 2026-09-02 | medium | An earlier `init --mode import` leaves domains that no later run will parent | `beadloom-gv0z` |
| 215 | 2026-09-01 | medium | The Gate reports an index problem as a rules configuration error | `beadloom-uz8x` |
| 210 | 2026-08-27 | medium | `active-sync` resolves no row when a bead id is written as a Markdown code span, and blames the id | `beadloom-weh1` |
| 209 | 2026-08-27 | high | `docs audit` verifies nothing in a non-English document and counts it as scanned anyway | `beadloom-ajyq` |
| 208 | 2026-08-26 | low | A module docstring can describe code that no longer exists, and nothing in this project can see it | `beadloom-aiha` |
| 206 | 2026-08-26 | medium | `docs/**/features/*/SPEC.md` is excluded from `docs audit` outright, so declared facts drift freely there | `beadloom-ik18` |
| 205 | 2026-08-26 | medium | Writing a factually correct number can manufacture a false stale fact | `beadloom-y3qu` |
| 203 | 2026-08-26 | low | Two stated behaviours in `doc_area` survive mutation | `beadloom-oqo4` |
| 202 | 2026-08-26 | medium | One `beadloom ci` run prints two different numbers for "CLI commands" under one name | `beadloom-sgxz` |
| 201 | 2026-08-26 | medium | `--format porcelain` drops `message` | `beadloom-ksub` |
| 200 | 2026-08-26 | low | An inert `docs_audit.ignore` triple is neither computed nor reported | `beadloom-jogg` |
| 199 | 2026-08-26 | low | The Gate's lint line cannot distinguish "the rule checked nothing" from "the rule found one warning" | `beadloom-i3d5` |
| 197 | 2026-08-26 | medium | Four other rule types still report a TOTAL stand-down as `warn`, so an escalation still evaporates for them | `beadloom-cdgn` |
| 190 | 2026-08-23 | low | `docs audit` reads a version mentioned as an EXAMPLE as a claim about this project | `beadloom-6nk6` |
| 184 | 2026-08-23 | medium | `config-check --project <dir>` crashes with a raw sqlite error on a project that has no index | `beadloom-leio` |
| 179 | 2026-08-23 | medium | How many rule types exist? Three documents give three answers and all of them are wrong | `beadloom-i7m2` |
| 176 | 2026-08-23 | low | An incremental `reindex` prints `Imports: 0` and `Rules: 0` on the run that refreshed them | `beadloom-e5g0` |
| 167 | 2026-08-22 | low | `sync-check` prints one `[stale]` line per pair, so a single stale doc reads as a wall of 28 identical lines | `beadloom-7qo4` |
| 166 | 2026-08-22 | medium | Adding one CLI command drifts six reference docs, and `sync-update --all --yes` does not cover them | `beadloom-4wps` |
| 163 | 2026-08-20 | medium | `sync-update` can re-attest a doc nobody read | `beadloom-9glj` |
| 162 | 2026-08-20 | high | 🔴 `doctor` should audit the PRODUCED graph, not just the code | `beadloom-uxqc` |
| 161 | 2026-08-20 | medium | `docs audit` checks numeric facts but never checks that a documented identifier still exists | `beadloom-431c` |
| 160 | 2026-08-19 | high | 🔴 AsyncAPI ingestion is documented as a capability but wired to nothing | `beadloom-ba9w.29` (the claims), `beadloom-g79p` (the wiring, deferred) |
| 158 | 2026-08-19 | medium | No signal for a bounded context that is too large by SUBTREE | `beadloom-1d70` |
| 149 | 2026-08-05 | low | `graph --format c4 --level component --scope <ref>` on a node with no internals prints a single useless `C4Container` instead of saying so | `beadloom-qxp2` |
| 148 | 2026-08-05 | medium | `lint` prints machine porcelain when stdout is not a TTY | `beadloom-i8k1` |
| 147 | 2026-08-05 | high | 🔴 `beadloom lint` MUTATES the index | `beadloom-tlzl` |
| 145 | 2026-08-03 | medium | `ctx <ref> --json` returns the REPO-WIDE `code_symbols` array, not the focused node's | `beadloom-pprp` |
| 140 | 2026-07-29 | low | `ci`/`sync-check` doc-stale output is one line PER stale symbol occurrence | `beadloom-7qo4` |
| 138 | 2026-07-02 | medium | `docs generate` silently no-ops on a coarse graph; no monolith-drift guard; `component`→`DOC.md` not generated | `beadloom-uh5u` |
| 134 | 2026-06-16 | low | `sync-update --yes --all` never reaches fixpoint for `reference` (`watches=`) docs | `beadloom-4wps` |
| 95 | 2026-05-28 | medium | Per-bundle full table scan of `code_symbols` won't scale; L2 `bundle_cache` is not on the build path | `beadloom-ay6b` |

### Entries

539. [2026-12-16] [HIGH] a UTC suffix prevents federation on Python 3.10

    **Severity:** high (a required check could not reach the S4 test-edge assertions)
    **Command:** run the federation test `test_the_hub_carries_from_tests_onto_the_federated_edge`
    with CPython 3.10. Supply `2026-10-21T00:00:00Z` as the injected UTC clock.
    **Context:** [PR #110, Python 3.10](https://github.com/zoologov/beadloom/actions/runs/49639459103/job/152882293062)
    at `5b6d6248`. The #338 regression scenario is unchanged.
    **Issue:** aggregation raised ValueError on the injected time. The same suffix on
    `exported_at` made the satellite age unknown when the reference clock used an offset.
    **Expected:** both UTC spellings give the same age, retain the original export string,
    and leave invalid timestamps unknown.
    **Bead:** `beadloom-ba9w.34`
    **measured_on:** 2026-12-16, CPython 3.10.1, three failing cases before the repair.
    Review found three malformed suffixes that were incorrectly accepted by an intermediate
    version. After adding those cases the federation suites passed 100 tests each on
    3.10.1, 3.12.12 and 3.13.7.

538. [2026-12-15] [HIGH] the S4 ownership fixture needs the machine's Git identity

    **Severity:** high (a required PR check stops before the ownership assertion)
    **Command:** run the gate ownership integration tests under `GIT_CONFIG_GLOBAL=/dev/null`,
    `GIT_CONFIG_NOSYSTEM=1` and `git -c user.useConfigOnly=true` via the Git config environment.
    **Context:** [PR #110, tests-locale (C)](https://github.com/zoologov/beadloom/actions/runs/49634385247/job/152863904203)
    at `ce0cfcb8` exited 128 in the second commit of the delta fixture introduced by #400.
    **Issue:** the fixture supplied an identity for its baseline, then relied on the
    developer's Git configuration for the change. The same test failed in isolation.
    **Expected:** use the fixture's existing commit helper and keep the original claim
    and ownership assertions.
    **Bead:** `beadloom-ba9w.33`, S4 regression from `2964a069`.
    **measured_on:** 2026-12-15, Linux CI and Darwin arm64. With the helper, all 15
    ownership tests pass under both C and ISO8859-1 without a global identity.

537. [2026-12-15] [MEDIUM] physical lines and interpolated Ruby heredocs in a Gemfile

    **Severity:** medium (two regressions of #536 under the S4 boundary)
    **Command:** on the indexed monorepo fixture run `beadloom setup-rules --refresh` then `beadloom doctor`. Put `gem "rspec"` inside a heredoc opened with `notes = <<~"RUBY"`. Before that gem, put the text `text`, a form feed and `RUBY` on one physical line. A second fixture opens with `notes = "#{<<~'RUBY'}"` and needs no form feed.
    **Context:** both examples pass Ruby 2.6.10 `-c`. Ripper identifies a complete heredoc in each.
    **Issue:** `d48fbe3f` wrote a Tests line and confirmed rspec in both. Neither `940715cc` nor `3fd90331` did. Eight additional splitlines boundaries reproduced the first finding.
    **Expected:** keep real declarations, read physical lines and recognize openers in expressions inside interpolating strings. Literal and escaped examples stay inert.
    **Bead:** `beadloom-ba9w.32`. Independent review `beadloom-d5i5` pass 6. Pass 7 and the S4 PR depend on this repair.
    **measured_on:** 2026-12-15, `d48fbe3f`, Darwin arm64, CPython 3.13.7.

536. [2026-11-22] [MEDIUM] a quoted Ruby heredoc delimiter containing a hyphen survives the #531 fix and its body becomes dependencies

    **Severity:** medium (a valid Ruby heredoc still renders a phantom Tests line and doctor confirms it; this is an unanswered part of the S4 regression #531, so it remains inside the frozen slice)
    **Command:** fresh fixture `/tmp/bdl083-d5i5-hyphen-20261122-01` at `3fd90331`: Gemfile `notes = <<~"RUBY-1"` with body `gem "rspec"` gives doctor `[ok] Test framework claim is declared by this project: rspec` and refresh `- **Tests:** rspec`; `ruby -c Gemfile` prints `Syntax OK` on Ruby 2.6.10. d5i5 pass 5 measured the same at 19:58.
    **Context:** #531 (`7kn9`, closed at `2822a968`) strips heredoc bodies using an identifier-shaped delimiter. Ruby’s quoted form accepts the measured hyphenated delimiter, which that pattern does not cover. Because the original bead is closed, this measured continuation gets a new entry.
    **Issue:** a valid quoted heredoc body is data and must contribute no dependency name.
    **Expected:** no identifier-only restriction inside a quoted delimiter; handle the delimiter by Ruby’s measured lexical rule, not by adding only one hyphen character; red first in the reader and doctor/renderer scenario; a dated population of valid quoted delimiter shapes validated by `ruby -c`; the #531 ordinary heredoc and POM cells and real declarations unchanged; doctor and agent-prime SPECs; CHANGELOG Fixed line.
    **Workaround:** use an identifier-only heredoc delimiter or keep declaration-shaped text out of the body.
    **Bead:** `beadloom-dni5` (filed by the coordinator on 2026-11-22 from d5i5 pass 5, independently re-measured; S4 regression, before pass 6; `d5i5` and `7bi4` depend on it; wave shape by `waves`)
    **measured_on:** 2026-11-22 9.0.0 (`3fd90331` by the reviewer and by the coordinator; Ruby 2.6.10 `Syntax OK`)

535. [2026-11-22] [LOW] `waves` reports the S3 parallel override as expired but still applies it

    **Severity:** low (the override is inert for the plan measured, so no wrong wave resulted; the exit condition is nevertheless ignored, which is the deliberate-debt rule losing its force)
    **Command:** `beadloom waves beadloom-7kn9 beadloom-jtf4` at `05bb5648` on 2026-11-22: `FINDING: expired_override: [beadloom-k6f1, beadloom-wvcc, beadloom-al1i, beadloom-d9te, beadloom-8pzg, beadloom-3jlv] passed its exit condition (2026-11-03) and still applies`, beside `inert_override`; measured by beadloom 9.0.0 from the working source
    **Context:** the S3 measurement override was declared until 2026-11-03. The date has passed, the shape is the same with and without it, and the declaration is still read.
    **Issue:** an exemption whose `until` has passed remains active; reporting the expiry does not stop its effect.
    **Expected:** an expired override is ignored or the plan is refused with the override and its `until` named; red first with a dated fixture plan; plain and JSON output; the waves SPEC; CHANGELOG line.
    **Workaround:** remove the inert S3 override from `.beadloom/flow.yml`; the measured wave shape is unchanged.
    **Bead:** `beadloom-88r5` (filed by the coordinator on 2026-11-22 from d5i5 pass 4, or from its `waves` planning run; S5 by the freeze; the S5 queue after the S4 merge; wave shape by `waves`)
    **measured_on:** 2026-11-22 9.0.0 (`05bb5648` by the coordinator over `waves 7kn9 jtf4`; `2822a968` by the coordinator over `waves jtf4`; `9e99152b` over `waves d5i5`; `3fd90331` over `waves dni5`, the same expired/inert instance)

534. [2026-11-22] [LOW] the #487 CHANGELOG entry repeats the unrecounted 20/10 population split instead of 16/14

    **Severity:** low (a false population in a release note; the code and the coordinator’s landing record carry the corrected counts)
    **Command:** d5i5 pass 4 read `CHANGELOG.md` at `79d8d36d` on 2026-11-22: the #487 entry says `20 with no fact line` and `The 10 projects with a line`; the coordinator’s y06r landing note of 2026-10-28 records 16 and 14 from the agent’s own before/after tables
    **Context:** y06r landed `8eb935bb` with the author’s 20/10 sentence. The coordinator recounted all 30 cells before the landing chore and recorded 16/14 in the ledger, ACTIVE, CONTEXT and the bead notes, but the CHANGELOG correction was not made.
    **Issue:** the released account contradicts the measured population.
    **Expected:** the entry states 16 fallback cells changed and 14 fact-line cells byte-identical; every other population claim unchanged; documentation-only correction; docs audit and the relevant self-checks green.
    **Workaround:** read the coordinator’s 16/14 recount in the y06r bead notes and CONTEXT.
    **Bead:** `beadloom-jtf4` (filed by the coordinator on 2026-11-22 from d5i5 pass 4; S4 regression, before `d5i5` pass 5; `d5i5` and `7bi4` depend on it; wave 1 of 1 by `waves` at `2822a968`, claimed and launched 2026-11-22; landed `9e99152b` and closed the same day (two population sentences corrected: 30 cells, all 16 fallback cells held the old sentence and changed, the 14 fact-line cells byte-identical; no other release-note claim changed; documentation-only, no attestation); green in a clean room over 1 file (230 documentation self-checks passed, 6 skipped), the fresh gate worktree at `9e99152b` `ci` rc 0 and nine parts 17 773 passed, 150 skipped, 12 xfailed, 0 failed (self_check+release 527.11 s); no outside findings. DEVIATION: the agent’s commit was not path-limited and captured `.beads/issues.jsonl` beside CHANGELOG, so the commit’s export holds the slot; no amend/reset was made, and the coordinator lands the released slot in the following export)
    **measured_on:** 2026-11-22 9.0.0 (`05bb5648` by the coordinator; `9e99152b` by the tech-writer and verified by the coordinator in CHANGELOG)

533. [2026-11-22] [MEDIUM] a non-object `package.json` crashes init and the project-name readers with AttributeError

    **Severity:** medium (a valid JSON document of the wrong top-level shape crashes project initialization with a traceback; the failure is loud, not a false green; present at the S4 base)
    **Command:** fresh fixture `/tmp/bdl083-d5i5-classify-20261122-01/{current,base}-nonobject-name` holding only `package.json` `[]`: current `beadloom init --bootstrap -y` at `05bb5648` and base `uv run --frozen beadloom` at `940715cc` both rc 1, `AttributeError` through `detect_preset`; d5i5 also measured `manifest_project_name` raising on the same shape
    **Context:** JSON parsing succeeds and returns a list. Readers then call `.get` as though the document were an object. The reviewer measured the name reader; the coordinator’s end-to-end run shows preset detection reaches the same class before init completes.
    **Issue:** a parsed but non-object manifest is not a mapping and must not crash a reader or init.
    **Expected:** every project-name and preset reader treats a non-object JSON document as unread or no name, with no traceback and a clear normal result; red first over `[]`, then a dated population over the measured non-object JSON shapes; the agent-prime SPEC and init documentation; CHANGELOG line.
    **Workaround:** make the top level of `package.json` an object, or remove the invalid manifest before init.
    **Bead:** `beadloom-96e4` (filed by the coordinator on 2026-11-22 from d5i5 pass 4; S5 by the freeze; the S5 queue after the S4 merge; wave shape by `waves`)
    **measured_on:** 2026-11-22 9.0.0 (`05bb5648`; S4-base comparison `940715cc` where applicable)

532. [2026-11-22] [MEDIUM] doctor accepts a Tests claim naming only `pytest-cov`, while the renderer writes no Tests line

    **Severity:** medium (a false OK for a test-framework claim, but present unchanged at `940715cc`; the renderer’s S4 change removed its own false line rather than causing doctor’s)
    **Command:** fresh fixture `/tmp/bdl083-d5i5-classify-20261122-01/{current,base}-plugin-only` with `dependencies = ["pytest-cov"]` and a claim `Tests: pytest-cov`: doctor at `05bb5648` and `940715cc` reads `[ok] Test framework claim is declared by this project: pytest-cov`; current refresh leaves only `Current version: 1.0.0`, while base refresh wrote `Tests: pytest + pytest-cov`
    **Context:** #506 (`7dsh`) deliberately made the renderer require a declared framework, with call 5 covering the plugin-only shape. Doctor kept the older declared-name rule, so the two surfaces now disagree. No account defers doctor’s OK.
    **Issue:** a coverage plugin is not a test framework and cannot confirm the claim by itself.
    **Expected:** doctor follows the same declared-framework rule as the renderer: plugin-only is INFO/not verified, never OK; `pytest` beside the plugin still confirms; one shared rule; red first over both shapes; doctor and agent-prime SPECs; CHANGELOG line.
    **Workaround:** declare `pytest` beside `pytest-cov` when that is the framework in use.
    **Bead:** `beadloom-sfzs` (filed by the coordinator on 2026-11-22 from d5i5 pass 4; S5 by the freeze; the S5 queue after the S4 merge; wave shape by `waves`)
    **measured_on:** 2026-11-22 9.0.0 (`05bb5648`; S4-base comparison `940715cc` where applicable)

531. [2026-11-22] [MEDIUM] Gemfile heredoc and POM CDATA text become dependency declarations

    **Severity:** medium (false dependency names produce a false user-visible Tests line and a false OK; the renderer part is a measured regression of S4 work against `940715cc`, which puts the shared-reader fix inside the frozen slice)
    **Command:** fresh fixtures under `/tmp/bdl083-d5i5-classify-20261122-01`: current `05bb5648` over the Gemfile heredoc gives doctor `[ok] … rspec` and refresh `- **Tests:** rspec`; base `940715cc` gives the same doctor OK but only the no-facts fallback. Current POM CDATA gives doctor `[ok] … testng` and `- **Tests:** junit, testng`; base gives the same doctor OK and no Tests line. Full outputs in `claim-results.json`
    **Context:** the manifest readers match declaration syntax inside literal text. The base doctor already confirmed these names, while S4’s renderer began exposing them as fact lines. One root reader feeds both surfaces, so the fix covers the pre-existing doctor half with the S4 renderer regression.
    **Issue:** heredoc and CDATA contents are data, not Gemfile or POM declarations.
    **Expected:** heredoc and CDATA text contributes no dependency names; declared names, the renderer and doctor read one result; red first on the two measured fixtures; a dated before/after population over the measured Gemfile and POM shapes with doctor and CLAUDE.md rows side by side; every unaffected declaration byte-identical; doctor and agent-prime SPECs; CHANGELOG Fixed line.
    **Workaround:** do not place declaration-shaped text in heredocs or CDATA, and remove a Tests claim that only such text supports.
    **Bead:** `beadloom-7kn9` (filed by the coordinator on 2026-11-22 from d5i5 pass 4; S4 regression, before `d5i5` pass 5; `d5i5` and `7bi4` depend on it; wave 1 of 2 by `waves` at `05bb5648`, claimed and launched 2026-11-22; landed `2822a968` and closed the same day (7 files: `_gemfile_names` removes heredoc bodies and terminators while preserving opening lines, `_pom_names` removes CDATA before matching; the existing shared `declared_dependency_names` remains the one source for doctor and the renderer; two reader tests and two scenarios red first; all 6 measured rows changed, the real rails and junit declarations unchanged; doctor now warns over an unrefreshed phantom claim and the refreshed renderer emits no rspec and junit alone; doctor and agent-prime SPECs, CHANGELOG); green in a clean room over 7 files (14 targeted tests), the fresh gate worktree at `2822a968` `ci` rc 0 and nine parts 17 773 passed, 150 skipped, 12 xfailed, 0 failed (self_check+release 529.59 s); no outside findings; four calls in CONTEXT)
    **measured_on:** 2026-11-22 9.0.0 (`05bb5648` and `940715cc` by the coordinator before filing; `ccf1f2b0` before and `2822a968` after by the dev agent; `2822a968` by the coordinator: rspec and testng claims WARN, the refreshed Gemfile has no Tests line and POM has junit alone)

530. [2026-10-28] [LOW] a `python -m` run of the CLI module prints nothing and exits 0, and `python -m beadloom` refuses with no entry point

    **Severity:** low (nothing false is printed, because nothing is printed; but a run that ends silent with exit 0 reads as a run that found nothing to say, and a `cmp` built on two such runs compares two empty files and calls them equal, which is how the `ycv8` dev agent met it; the console script `beadloom` and a `-c` call of `main()` are unaffected; S5 by the S4 freeze)
    **Command:** `/Users/v.zoologov/beadloom/.venv/bin/python -m beadloom.services.cli doctor --project /Users/v.zoologov/beadloom`, found by the `ycv8` dev agent (#501) as F2 on 2026-10-28 and re-run by the coordinator at `4aefb72c`: rc 0, 0 bytes on stdout and stderr; `python -m beadloom doctor --project …`: `No module named beadloom.__main__; 'beadloom' is a package and cannot be directly executed`, rc 1; `grep -c __main__ src/beadloom/services/cli.py` prints `0` and `src/beadloom/__main__.py` does not exist
    **Context:** the CLI is reached through the console script `beadloom` (`[project.scripts]`), which calls `main()`; the module holds no `if __name__ == "__main__":` guard and the package no `__main__.py`, so Python's `-m` runs the module's imports and definitions and exits 0 having done nothing. A caller who cannot use the script — a scratch venv, a `cmp` between two source trees, a harness that pins the interpreter — gets silence.
    **Issue:** an exit 0 with nothing printed states that a command ran and had nothing to report; here no command ran.
    **Expected:** `python -m beadloom <command>` is the console script: a `src/beadloom/__main__.py` calling `main()`, and `services/cli.py` running `main()` under `__name__ == "__main__"` — or the `-m` run of the module refused with one line naming the entry point; red first with a subprocess over the measured form; the CLI document where it names how the CLI is invoked; CHANGELOG line.
    **Workaround:** call the console script `/Users/v.zoologov/beadloom/.venv/bin/beadloom`, or `python -c 'from beadloom.services.cli import main; main()'`.
    **Bead:** `beadloom-mfrs` (filed by the coordinator on 2026-10-28 from the `ycv8` dev agent's hand-off F2, re-run by the coordinator at `4aefb72c`; S5 by the freeze; the S5 queue after the S4 merge; wave shape by `waves`)
    **measured_on:** 2026-10-28 9.0.0 (`4aefb72c` by the dev agent and by the coordinator)

529. [2026-10-28] [LOW] the CLAUDE.md project-info section names an unread manifest nowhere once a fact line stands

    **Severity:** low (nothing the section prints is false — #183's rule holds — but a section reading `- **Stack:** Python` with no tool line reads as a project that declares no tool, while the file that would declare them was present and unread, and no doctor row names it either; found by the coordinator in the `y06r` dev agent's population table, which the agent's call 9 accepted as the cell `flow.yml` declaring a stack never reaching the sentence; S5 by the S4 freeze)
    **Command:** `beadloom setup-rules --refresh` and `beadloom doctor` over a `package.json` holding a `//` comment (not JSON) beside a `.beadloom/flow.yml` declaring `stack: [python]`, measured by the `y06r` dev agent on 2026-10-28 at `3cb37481` and `8eb935bb` alike (cell `manifest=unread-jsonc-package-json flow=python` of `scratchpad/y06r/before/table.txt` and `after/table.txt`) and re-run by the coordinator at `8eb935bb` over `scratchpad/y06r/after/cells/unread-jsonc-package-json__flow-python`: rc 0, the project-info region `- **Stack:** Python` and nothing else; `Doctor: 14 check(s) clean; measured by beadloom 9.0.0 from /Users/v.zoologov/beadloom/src/beadloom`, no row naming `package.json`. The same manifest with no `flow.yml` (cell `flow=absent`) renders `- _No project facts read: Beadloom could not read `package.json` (not JSON: Expecting property name enclosed in double quotes at line 2, column 3). The project has no `.beadloom/flow.yml` file to declare a stack._`; the commented `package.json` beside a `Cargo.toml` declaring `2.0.0` with `flow.yml` declaring python renders `- **Stack:** Python` alone — the unread file ahead of `Cargo.toml` stops the version walk (#479's call 1), so neither the version nor the unread file is on the page
    **Context:** #487 (`y06r`, landed `8eb935bb`) made the no-fact sentence name what was read and what it yielded, the unread manifests included with their reasons; the sentence is the region's fallback and is rendered only when no fact line stands, so a `flow.yml` stack line, a version line or a tests line replaces the whole of it, the unread file's name included. #478 (`atvb`) gave doctor a row naming an unread manifest, but only under a tests claim; with no claim there is no row.
    **Issue:** the one surface that named the unread manifest is the fallback, and a fact line removes the fallback; a reader of the section cannot tell a project that declares no tool from one whose manifest was not read.
    **Expected:** the unread manifests named in the section whenever one exists — an italic line beside the fact lines in #487's words (`Beadloom could not read `package.json` (<reason>).`), rendered once, so the no-fact sentence and the line never both name a file; the walk-stopping unread file ahead of a version manifest named the same way; doctor unchanged unless a row reads the claim; red first over the measured cell; a population table over (fact line: `flow.yml` stack / version / tests) × (unread manifest: the JSONC `package.json`, a non-UTF-8 `pyproject.toml`) before and after, dated, with the `measured by` suffix; every other line byte-identical; the agent-prime SPEC paragraph; CHANGELOG line.
    **Workaround:** read `doctor`'s dependency row under a tests claim, or remove the `flow.yml` stack line to see the fallback sentence.
    **Bead:** `beadloom-26lh` (filed by the coordinator on 2026-10-28 from the coordinator's reading of the `y06r` dev agent's population table, re-run at `8eb935bb`; S5 by the freeze; the S5 queue after the S4 merge; wave shape by `waves`)
    **measured_on:** 2026-10-28 9.0.0 (`3cb37481` and `8eb935bb` by the dev agent, `8eb935bb` by the coordinator)

528. [2026-10-28] [LOW] doctor's version row says `could not read pyproject.toml` over a `version = 1` it read, the words ruling 18 called false

    **Severity:** low (the verdict is INFO and `not verified`, and the parenthesis names the shape it met; the words `could not read` over a file that was read are the ones the owner's ruling 18 of 2026-10-27 called a false word for #496, whose bead followed the Cargo inheritance and left the not-a-string shapes as they were; S5 by the S4 freeze of the same day — not a regression of S4 work, since #479 replaced `declares none` with these words; owner question 24 asks whether ruling 18 pulls it into S4 before `d5i5` pass 4)
    **Command:** `beadloom doctor` over a `pyproject.toml` holding `[project]`, `name = "app"`, `version = 1`, `dependencies = ["click"]` with CLAUDE.md claiming `- **Current version:** 1.0.0`, found by the `y06r` dev agent (#487) as F1 on 2026-10-28 over `scratchpad/y06r/probe/f1` and re-run by the coordinator at `8eb935bb`: rc 0, `[info] CLAUDE.md claims version 1.0.0; Beadloom could not read pyproject.toml (version is not a string) — not verified.`, `Doctor: 14 check(s): 0 error(s), 0 warning(s), 1 info; measured by beadloom 9.0.0 from /Users/v.zoologov/beadloom/src/beadloom`
    **Context:** #479 (`k33s`) gave the version reader one walk and the reason `version is not a string` for a number, a float, a table and null, printed after `could not read <file>`; ruling 18 (2026-10-27) called `could not read` over a read file a false word and #496 (`ihbb`) followed the Cargo inheritance, the one shape that entry named; #487 (`y06r`, call 5) words the same fact in CLAUDE.md as `Beadloom read no version from `pyproject.toml` (version is not a string)`. Doctor and CLAUDE.md now word one fact two ways.
    **Issue:** the file was opened and parsed; the value under `version` is a number. `could not read` states a reading that failed where the reading succeeded and the value was of the wrong kind.
    **Expected:** doctor's version row over a manifest that was read and whose version is a number, a float or null names what was read and what it yielded — `read no version from <file> (version is not a string)` in #487's words, or one wording decided once for both surfaces — over `pyproject.toml`, `package.json` and `Cargo.toml` alike; `could not read` kept for a file that did not parse (#479's unread manifests); red first with the measured manifest; a population table over the three manifests × (number / float / null / string) before and after, dated, with the `measured by` suffix; the CLAUDE.md line and the doctor row quoted side by side for every cell; the doctor SPEC and the agent-prime SPEC where they list the reasons; CHANGELOG line.
    **Workaround:** write the version as a string.
    **Bead:** `beadloom-353b` (filed by the coordinator on 2026-10-28 from the `y06r` dev agent's hand-off F1, re-run by the coordinator at `8eb935bb`; S5 by the freeze, owner question 24 open; the S5 queue after the S4 merge; wave shape by `waves`)
    **measured_on:** 2026-10-28 9.0.0 (`3cb37481` and `8eb935bb` by the dev agent, `8eb935bb` by the coordinator)

527. [2026-10-28] [LOW] a docstring in `ref_attestation.py` says the closing line counts every row the check judged, the word #465 retired for that count

    **Severity:** low (not user-visible: the code's own words state the rule #465 retired beside the implementation of the new one — the class of #389, whose three strings were corrected by `3tnn`)
    **Command:** `grep -c 'every row the check judged' src/beadloom/application/ref_attestation.py` at `58a45dd8` prints `1` (the coordinator, 2026-10-28); found by the `x1dl` dev agent as F1 by `grep -n judged` over `src/`: `ref_attestation.py:317` reads `The closing line: every row the check judged, by verdict, zero included.`
    **Context:** #465 (`x1dl`, landed `58a45dd8`) made 'read' the population and 'judged' the rows with a verdict, with the unverified and exempt rows named apart, in the `sync-check`, `cli` and `doc-sync` nodes; the line the docstring describes counts every row by verdict, the unverified and the exempt included, so under rule (a) its word is 'read'. The `ref-attestation` node was outside the bead's refs and the agent left it, as the rules asked.
    **Issue:** the code's own words state the retired rule next to the implementation of the current one; nothing in this project reads a docstring against the SPEC (#208).
    **Expected:** the docstring says 'read' in #465's vocabulary; every docstring and comment over `src/` that carries 'judged' listed (`grep -rn judged src/`, the population quoted before and after) and judged against the sync-check SPEC's paragraph "What 'judged' covers (BDL-UX #465)"; no behaviour changes and no printed word moves, pinned by the existing goldens; no CHANGELOG line unless a printed word moves.
    **Workaround:** none needed: the SPEC and the printed note are right; the docstring is what lags.
    **Bead:** `beadloom-q4y1` (filed by the coordinator on 2026-10-28 from the `x1dl` dev agent's hand-off F1; S5 by the freeze; the S5 queue after the S4 merge; wave shape by `waves`)
    **measured_on:** 2026-10-28 9.0.0 (`58a45dd8`, counted by the coordinator)

526. [2026-10-28] [LOW] the composed roles and templates state a coverage floor of 80% and a docs layout `docs/domains/<domain>/…` for every project — the flow's prescriptions in the grammar of facts, or facts to read

    **Severity:** low, rule first (the owner's call of #490's kind: whether `Coverage: minimum 80%`, `coverage >= 80%` and `Docs live under `docs/domains/<domain>/README.md` …` are prescriptions of the shipped flow — then said so in words — or facts about the project — then read, `[tool.coverage.report] fail_under` and the docs layout, and dropped where nothing is declared)
    **Command:** at `bfb52924` over `scratchpad/w2dq/pop-after1/py-nothing` (composed by the `w2dq` dev agent after its change; `[project]` only) and `scratchpad/w2dq-f/py-nothing-fsd` (the same project composed with `architecture: fsd` by the coordinator 2026-10-28, `setup-agentic-flow --project` rc 0): `.claude/commands/templates.md:219` `- **Coverage:** minimum 80%`; `.claude/agents/test.md:3` and `:71` `coverage >= 80%`, `Target **>= 80%**`; `.claude/agents/review.md:37` `coverage >= 80%`; `.claude/agents/tech-writer.md:291` (ddd) and `:290` (fsd) `Docs live under `docs/domains/<domain>/README.md` and `docs/domains/<domain>/features/<feature>/SPEC.md`. Edit ONLY under `docs/`.`; the `.cursor/agents/` copies the same; the project declares no coverage configuration and holds no `docs/`
    **Context:** #490 dropped `--cov-fail-under=80` from the test role with no reader added (call 14) and kept the core's `minimum 80%` and `>= 80%` as prescriptions pending the owner's word (the agent's F4); the Python tech-writer overlay's docs sentence was left unchanged (F5, call 20). Under rule (a) of question 16 a row that cannot be read is not written as a fact, and a prescription says in words that it is one.
    **Issue:** two sentences in the grammar of facts for every project: a floor the project may set elsewhere, or not at all, and a layout a FSD project or a project with another docs root does not have.
    **Expected:** rule first, the owner's word — (a) prescriptions: reworded to say the flow asks for them (a floor of 80% unless the project's coverage configuration sets one; the documents Beadloom generates live where `docs generate` writes them), or (b) facts: a reader for `[tool.coverage.report] fail_under` (and `.coveragerc`, `setup.cfg`) and for the docs root, rendered through #490's region and dropped where nothing is declared; then red first over the two fixtures, the population table, the flow-composer SPEC, CHANGELOG line.
    **Workaround:** a project fragment overriding the sentences.
    **Bead:** `beadloom-vp0m` (filed by the coordinator on 2026-10-28 from the `w2dq` dev agent's hand-off; S5 by the freeze; the S5 queue after the S4 merge; wave shape by `waves`; rule first — owner question 23, do not start before the owner's word)
    **measured_on:** 2026-10-28 9.0.0 (`bfb52924`, measured by the coordinator)

525. [2026-10-28] [LOW] the MCP `complete_bead` tool, the installed pre-commit hook and the `setup-ai-techwriter` pipelines run this repository's toolchain for every adopter: a FAIL verdict, a ruff warning and a pipeline red on a project declaring only `[project]`

    **Severity:** low (false verdicts under the adopter's name: `complete_bead` answers `test suite failed: no tests ran` with the remediation `run `uv run pytest`` for a project that declares no pytest; the scaffolded pipeline fails at `uv sync` on extras the project does not have; the hook prints `Warning: ruff lint violations in this commit` from whichever ruff PATH holds for a project that declares no ruff, mode warn — none of the three is the adopter's toolchain)
    **Command:** at `bfb52924` over `scratchpad/w2dq-f/py-nothing-1` and `py-nothing-idx` (a `pyproject.toml` declaring only `[project] name = "bare"`, `version = "0.0.1"`; the second copy reindexed), measured by the coordinator 2026-10-28: (F1) the MCP tool `complete_bead` over the indexed copy answers a finding `kind: tests, rule: pytest, why: test suite failed: no tests ran in 0.00s, remediation: run `uv run pytest` and fix the failing tests` (the agent's reading: `src/beadloom/services/mcp_server.py` runs `["uv", "run", "pytest", "-q"]` at line 877 and words the remediation at 1023); (F2) `install-hooks` writes a pre-commit hook whose ruff leg runs `uv run ruff check <staged files>` behind `command -v uv` and no declaration gate — over a staged `bad.py` it printed `Found 2 errors.` and `Warning: ruff lint violations in this commit (in the repository root)`, while the mypy leg of the same hook read `Typed surface: NOT CHECKED -- pyproject.toml declares no [tool.mypy] section`; (F3) `setup-ai-techwriter --platform github` and `--platform gitlab` (rc 0) write `uv sync --extra dev --extra languages` into four jobs, `uv run pytest` (`.gitlab-ci.yml:64`; the workflow's lines 97 and 184) and `uv run beadloom ci`; on the fixture `uv sync --extra dev --extra languages` (uv 0.10.0) answers `error: Extra `dev` is not defined in the project's `optional-dependencies` table`
    **Context:** #490 (`w2dq`, landed `bfb52924`) made the composed flow state a tool only where the project declares it, through `read_declared_tooling` and the `stack-commands` region of the composed core; the dev agent's findings F1–F3 name the carriers outside the composed flow that still run this repository's commands for every adopter. The hook's mypy leg already gates on the project's declaration (`[tool.mypy]`), so the shape exists in the same file; `dev` and `languages` are this repository's extras (#415 names them for the gate worktree).
    **Issue:** three product surfaces run this repository's commands as the adopter's and report the result under the adopter's name: a verdict about a test suite the project never declared, a lint warning from a ruff the project never chose, and a pipeline that fails before its first job on extras the project does not have.
    **Expected:** each carrier runs a command only for a tool the project declares, read through #490's reader (`read_declared_tooling` and the `stack_commands` renderer, shared not copied): `complete_bead` runs the project's test command where one is read and otherwise reports the tests as `not run` with the reason and no FAIL; the hook's ruff leg gates on ruff's declaration as its mypy leg gates on `[tool.mypy]`, with `uv run` only where uv is read; the scaffolded pipelines install what the project declares (`uv sync` with the project's own extras or none; a test job only where a test command is read), composed from the same reader; red first over the measured fixture; the mcp-server, cli and ai-techwriter-setup SPECs where they state what runs; CHANGELOG Fixed line.
    **Workaround:** declare pytest, ruff and `dev`/`languages` extras, or edit the scaffolded pipeline by hand and ignore the hook's ruff warning.
    **Bead:** `beadloom-uec1` (filed by the coordinator on 2026-10-28 from the `w2dq` dev agent's hand-off; S5 by the freeze; the S5 queue after the S4 merge; wave shape by `waves`)
    **measured_on:** 2026-10-28 9.0.0 (`bfb52924`, measured by the coordinator with uv 0.10.0 beside it)

524. [2026-10-28] [LOW] a `package.json` with a UTF-8 byte-order mark gives no project name while the same file's version is read

    **Severity:** low (a false word — the folder's name where the manifest declares one — in `prime`'s first line, `init`'s root and the CLAUDE.md heading on a first composition; exit 0 everywhere; two readers of one file disagree about whether it can be read)
    **Command:** at `cdb88665` over `scratchpad/v3os-f/bom-package-json` (`package.json` beginning with `EF BB BF`, declaring `"name": "js-real"` and `"version": "1.0.0"`; `**Current version:** 1.0.0` claimed), measured by the coordinator 2026-10-28: `beadloom doctor --project <root>` reads `[ok] Version claim matches: 1.0.0`, rc 0; `beadloom prime --project <root>` line 1 reads `# Project: bom-package-json` (the folder); `manifest_project_name(<root>)` returns `None`; node v18.20.8: `JSON.parse` of the raw text fails with `Unexpected token ﻿ in JSON at position 0`, and with the mark stripped — what npm's own reader does — it reads `js-real`
    **Context:** the `v3os` dev agent's finding F1 (#482): the name reader's `package.json` branch gives `json.loads` the text with the mark and catches the failure as 'no name', while #482 taught the TOML branch to decode as `utf-8-sig` (call 3) and the version reader of the same file already reads through the mark; #478's not-read reasons are about the dependency readers and do not reach the name
    **Issue:** one file, three readers, two answers: the version reader and npm read it, the name reader does not, and the project is named after its folder without a word saying why.
    **Expected:** the name reader decodes `package.json` as `utf-8-sig`, as the TOML branch and the version reader do — one decode for the file, written once; red first with the measured manifest; the population table in the agent-prime SPEC gains the row (today's row says `None` for a BOM-led package.json and must change); CHANGELOG Fixed line.
    **Workaround:** save `package.json` without a byte-order mark.
    **Bead:** `beadloom-iky5` (filed by the coordinator on 2026-10-28 from the `v3os` dev agent's hand-off; S5 by the freeze; the S5 queue after the S4 merge; wave shape by `waves`)
    **measured_on:** 2026-10-28 9.0.0 (`cdb88665`, measured by the coordinator with node v18.20.8 beside it)

523. [2026-10-28] [LOW] a static `[project] version` written as a TOML multi-line string is reported as declaring no version

    **Severity:** low (INFO, not verified, exit 0; a false word — `declares none` over a manifest every backend builds from — of #479's family, over a valid TOML string the line reader does not match; not a regression: the shape read `declares none` before #503 too)
    **Command:** `beadloom doctor --project <root>` at `34792412` over `scratchpad/uhbd-f/57-static--triple-quoted-TOML-string` (`[project]` with `version = """1.0.0"""` under `build-backend = "hatchling.build"`, `**Current version:** 1.0.0` claimed), measured by the coordinator 2026-10-28: `[info] CLAUDE.md claims version 1.0.0; this project declares none in pyproject.toml, package.json or Cargo.toml — not verified.`, rc 0; the backends' own `prepare_metadata_for_build_wheel` in the same fixture: hatchling `1.0.0`, setuptools `1.0.0`
    **Context:** the `uhbd` dev agent's finding F2 (#503), measured in its population table (row 57) and re-measured by the coordinator: the static reader matches `version = "…"` on one line and TOML's multi-line basic string is not that line, so the manifest reads as declaring no version; #479's call 7 recorded that the TOML readers still have no parse step, and #475 expects a `tomllib` parse (`tomli` on 3.10) for the dependency arrays
    **Issue:** a valid `[project] version` reads as absent because the reader is a line regex, not a TOML parse; the row names three manifests as declaring none over a file that declares `1.0.0`.
    **Expected:** the static `[project]` and `[tool.poetry]` version read through a TOML parse (`tomllib`, `tomli` on 3.10) — the same parse step #475 expects for the arrays, one reader, not a second regex for the multi-line form; a manifest the parse refuses keeps #479's `could not read` row; red first with the measured manifest; the doctor SPEC's population table row 57 updated; CHANGELOG Fixed line. The same parse serves `manifest_project_name`'s key read, which answers `fake` over a `name = "fake"` line inside a multi-line `description` string of `[project]` — the `v3os` dev agent's F2 (#482), measured at `36b07a02` and after `cdb88665` (`('fake', 'pyproject.toml')` before and after; the key reader matches lines, not keys outside strings) — so that case answers `real`; the agent-prime SPEC's name-reader table gains the row.
    **Workaround:** write the version as a one-line basic string.
    **Bead:** `beadloom-j98e` (filed by the coordinator on 2026-10-28 from the `uhbd` dev agent's hand-off; S5 by the freeze; the S5 queue after the S4 merge; wave shape by `waves`)
    **measured_on:** 2026-10-28 9.0.0 (`34792412`, measured by the coordinator with hatchling 1.32.4 and setuptools 84.2.1 beside it)

522. [2026-10-28] [LOW] a `pyproject.toml` version with surrounding whitespace is reported as `1.0.0` while setuptools refuses to build it

    **Severity:** low (an `[ok]` verdict and a rendered number over a manifest one backend refuses — a number for a build that fails, of #503's family, over a shape where the two backends disagree; not a regression: before #503 the row read ` 1.0.0 ` with the spaces, a false number for both backends)
    **Command:** `beadloom doctor --project <root>` at `34792412` over `scratchpad/uhbd-f/37-static--whitespace---1-0-0` (`[project] version = " 1.0.0 "` under `build-backend = "hatchling.build"`, `**Current version:** 1.0.0` claimed) and `39-setuptools-attr--whitespace---1-0-0` (`attr` to a module whose `__version__ = " 1.0.0 "`), measured by the coordinator 2026-10-28: `[ok] Version claim matches: 1.0.0`, rc 0, for both; the backends' own `prepare_metadata_for_build_wheel` in the same fixtures (the `uhbd` agent's `backends-venv`, hatchling 1.32.4, setuptools 84.2.1): hatchling `1.0.0`, setuptools `build fails: InvalidVersion: Invalid version: '.1.0.0.'` — for the static form and for the attr
    **Context:** the `uhbd` dev agent's finding F1 (#503), measured in its population table (rows 37–40) and re-measured by the coordinator: `packaging.version.Version` strips surrounding whitespace, so #503's normal form is `1.0.0`; setuptools' `_normalization.safe_version` replaces each space with a dot before parsing and refuses `.1.0.0.`; hatchling and poetry-core accept the value. #503's rule is `the version as the build reports it`, and here the two builds report different things
    **Issue:** Beadloom reports `1.0.0` and `[ok]` for a project whose declared backend (setuptools) does not build; the same manifest under hatchling builds `1.0.0`, so the answer depends on the backend and Beadloom reads none.
    **Expected:** RULE FIRST, the owner decides: (1) Beadloom reads the declared `build-backend` and reports the version that backend builds — the whitespace manifest named as invalid under setuptools (through #495's or #479's reason row) and `1.0.0` under hatchling; or (2) Beadloom reports the PEP 440 normal form whatever the backend does, and the SPEC says so in those words beside the population table. Either way red first with the two measured manifests; the doctor SPEC's population table rows 37–40 updated; CHANGELOG line if the behaviour changes.
    **Workaround:** write the version without surrounding whitespace.
    **Bead:** `beadloom-04tc` (filed by the coordinator on 2026-10-28 from the `uhbd` dev agent's hand-off; S5 by the freeze; rule first — the owner decides whether Beadloom reads the declared build backend; the S5 queue after the S4 merge; wave shape by `waves`)
    **measured_on:** 2026-10-28 9.0.0 (`34792412`, measured by the coordinator with hatchling 1.32.4 and setuptools 84.2.1 beside it)

521. [2026-10-28] [LOW] a `[package.version]` table header holding `workspace = true` is not read as an inherited version

    **Severity:** low (INFO, not verified, exit 0; the header form is rare in practice — Cargo's own documentation shows the dotted and inline forms — but it is the same TOML value, and `declares none` over it is a false word of #496's family)
    **Command:** `beadloom doctor --project <root>` at `e09b704b` over `scratchpad/ihbb-f/f3-header-table` (`[workspace.package] version = "1.0.0"`, `[package] name = "app"`, then `[package.version]` with `workspace = true`; `**Current version:** 1.0.0` claimed), measured by the coordinator 2026-10-28: `[info] CLAUDE.md claims version 1.0.0; this project declares none in pyproject.toml, package.json or Cargo.toml — not verified.`, rc 0; the same value spelled `version.workspace = true` reads `[ok] Version claim matches: 1.0.0` at the same commit
    **Context:** the `ihbb` dev agent's finding F3 (#496), found by reading the reader and measured by the coordinator: the reader scans `[package]` for a `version` key and a `[package.version]` header opens a sub-table the scan does not enter, so the file reads as declaring no version at all
    **Issue:** three TOML spellings of one value — `version = { workspace = true }`, `version.workspace = true` and a `[package.version]` header — and the third reads `declares none` while the first two are followed to `[workspace.package]`.
    **Expected:** the reader resolves the `[package].version` value by TOML's rules over all three spellings (one rule, no third copy of the scan), so the header form inherits as the others do; red first with the measured manifest; the population table in the doctor SPEC gains the row; CHANGELOG line.
    **Workaround:** spell the inherited version as `version.workspace = true`.
    **Bead:** `beadloom-rowl` (filed by the coordinator on 2026-10-28 from the `ihbb` dev agent's hand-off; S5 by the freeze; the S5 queue after the S4 merge; wave shape by `waves`)
    **measured_on:** 2026-10-28 9.0.0 (`e09b704b`, measured by the coordinator)

520. [2026-10-28] [LOW] a workspace-only root `Cargo.toml` is reported as declaring no version, and the CLAUDE.md fallback says no `Cargo.toml` was found

    **Severity:** low (INFO, not verified, exit 0; the row names three manifests and says the project declares none, over a `Cargo.toml` that declares `1.0.0` for every member — a false word of #487's family, over a shape #487 did not measure)
    **Command:** `beadloom doctor --project <root>` at `e09b704b` over the `ihbb` agent's fixture `parent-root-is-workspace` (`[workspace] members = ["app"]`, `[workspace.package] version = "1.0.0"`, `app/Cargo.toml` with `version = { workspace = true }`; project root = the workspace root; `**Current version:** 1.0.0` claimed in CLAUDE.md), re-measured by the coordinator at `scratchpad/ihbb-f/f1-workspace-only`: `[info] CLAUDE.md claims version 1.0.0; this project declares none in pyproject.toml, package.json or Cargo.toml — not verified.`, rc 0; `setup-rules --refresh` wrote `_No project facts read: Beadloom found no `pyproject.toml`, `package.json` or `Cargo.toml`, and no `.beadloom/flow.yml` declaring a stack._`
    **Context:** the `ihbb` dev agent's finding F1 and judgement call 6 (#496): Beadloom reads only the project root's `Cargo.toml` and never a member, so a root that is a workspace and not a package meets no `[package]` table and falls through to `declares none`; #496 followed the inheritance only where a `[package]` table inherits
    **Issue:** a Rust workspace root declares the version of every member in `[workspace.package]`; doctor's row says the project declares none and the CLAUDE.md fallback says Beadloom found no `Cargo.toml`, both over a file Beadloom read.
    **Expected:** RULE FIRST, the owner decides: (1) a workspace-only root's `[workspace.package].version` is the project's version — read it, doctor compares it, the CLAUDE.md line renders it; or (2) it is not — then the row and the fallback name the shape (`Cargo.toml is a workspace root with no [package] table`), never `declares none` or `found no Cargo.toml`. Either way red first over the measured fixture; the doctor SPEC's population table and the agent-prime SPEC's fallback sentence; CHANGELOG line.
    **Workaround:** write the version into a `[package]` table at the project root, or point the project root at the member.
    **Bead:** `beadloom-zik0` (filed by the coordinator on 2026-10-28 from the `ihbb` dev agent's hand-off; S5 by the freeze; rule first — the owner decides whether the workspace version is the project's; the S5 queue after the S4 merge; wave shape by `waves`)
    **measured_on:** 2026-10-28 9.0.0 (`e09b704b`, measured by the coordinator)

519. [2026-10-28] [LOW] `sync-check` row order follows `sync_state` insertion order and moves after a reindex or an attestation

    **Severity:** low (nothing false is printed; a measurement trap — `cmp`-based before/after verification, which this project's bead rules require, fails with no change in content)
    **Command:** `beadloom sync-check` over this repository before and after a reindex and an attestation at `f1e1db03`, the two outputs compared by `cmp` and as sorted sets
    **Context:** the `gy2n` dev agent's finding F5 (#455): its before/after `cmp` over this repository differed in `[ok]` row order only — identical as sorted sets — when taken across two index states
    **Issue:** the rows are emitted in the order `sync_state` holds them, which a reindex or an attestation rewrites; the human, `--json`, `--report` and `--porcelain` outputs therefore differ between two runs over the same content, and a reader diffing two runs sees movement that is not a change.
    **Expected:** the rows ordered by a declared key — ref id, then document, then code — in every output, written once in the row population; the sync-check SPEC names the order; red first over a fixture whose index was built in two orders; this repository's outputs before and after identical as sorted sets and the sorted output identical to itself across a reindex.
    **Workaround:** compare the outputs as sorted sets.
    **Bead:** `beadloom-aomx` (filed by the coordinator on 2026-10-28 from the `gy2n` dev agent's hand-off; S5 by the freeze; the S5 queue after the S4 merge; wave shape by `waves`)
    **measured_on:** 2026-10-28 9.0.0 (`f1e1db03`, measured by the `gy2n` dev agent)

518. [2026-10-28] [LOW] the document-type rule is written twice: `change_detection.py` keeps its own `*.md` beside `doc_indexer.DOCUMENT_PATTERN`

    **Severity:** low (both copies say `*.md` today; a second copy is the shape that drifts the day one of them changes)
    **Command:** `grep -n 'rglob("\*.md")' src/beadloom/application/reindex/change_detection.py` at `f1e1db03` (line 113) beside `grep -n DOCUMENT_PATTERN src/beadloom/doc_sync/doc_indexer.py`
    **Context:** the `gy2n` dev agent's finding F4 and judgement call 12 (#455): `DOCUMENT_PATTERN` introduced as the one name for what the index reads; change detection left with its literal to keep the bead narrow
    **Issue:** `change_detection.py` decides which documents a reindex re-reads by its own `rglob("*.md")`, and `doc_indexer.py` decides which documents the index reads by `DOCUMENT_PATTERN`; the #455 reason `not a document type the index reads` is true of the second and silent about the first.
    **Expected:** change detection reads `DOCUMENT_PATTERN` (or a function beside it) and carries no literal of its own; a unit test holds the two readers to one pattern; the reindex DOC names the rule once; red first.
    **Workaround:** none needed while both say `*.md`.
    **Bead:** `beadloom-mucg` (filed by the coordinator on 2026-10-28 from the `gy2n` dev agent's hand-off; S5 by the freeze; the S5 queue after the S4 merge; wave shape by `waves`)
    **measured_on:** 2026-10-28 9.0.0 (`f1e1db03`, measured by the `gy2n` dev agent)

517. [2026-10-28] [LOW] `sync-check --porcelain` names no declared document its count holds and no row shows

    **Severity:** low (porcelain prints no count, so no number disagrees with its rows; the entry is absent from one output and present in three)
    **Command:** `beadloom sync-check --porcelain` at `f1e1db03` over the `3x0f` fixtures `fx/ref` and `fx/txt`
    **Context:** the `gy2n` dev agent's judgement call 11 (#455): `--porcelain` and `--since` left unchanged, a test pinning the porcelain record; flagged for the owner
    **Issue:** after #455 the human, `--json` and `--report` outputs name `../NOTES.md` (`refused: outside docs/`) and `docs/x.txt` (`not a document type the index reads`); `--porcelain` prints its pair records and nothing for either entry. A consumer reading porcelain alone — the shipped GitHub action's step, #426 — never learns of a declared document the index dropped.
    **Expected:** RULE FIRST, the owner decides: (1) the 2026-10-25 ruling 'never dropped silently' reaches every output of `sync-check`, so porcelain carries one record per named entry with its reason token (`refused_outside_docs_dir`, `not_a_document_type`, `not_indexed`) in the same shape as a pair record, documented in the sync-check SPEC beside the porcelain format; or (2) porcelain is a pair-row format by contract and the SPEC says so in one sentence. Either way red first over the two #455 fixtures.
    **Workaround:** read `--json`'s `declared_without_row` beside porcelain.
    **Bead:** `beadloom-zz2f` (filed by the coordinator on 2026-10-28 from the `gy2n` dev agent's hand-off; S5 by the freeze; the S5 queue after the S4 merge; wave shape by `waves`)
    **measured_on:** 2026-10-28 9.0.0 (`f1e1db03`, measured by the `gy2n` dev agent)

516. [2026-10-28] [LOW] `sync-update --pair` refuses the project-relative spelling of a document that `sync-check`'s `[missing]` row uses

    **Severity:** low (the error names the spelling it accepts, so nothing is false; the rows disagree among themselves, which made the #455 identity test strip `docs/` from one row kind)
    **Command:** `beadloom sync-update sync-check --yes --pair docs/domains/doc-sync/features/sync-check/SPEC.md --code src/beadloom/doc_sync/declared_docs.py` at `af7019d6`; `beadloom sync-check` over the `3x0f` fixture `fx/ref`
    **Context:** the `gy2n` dev agent attesting the pairs it edited (#455), and its identity test over `sync-check`'s rows; measured 2026-10-28
    **Issue:** `sync-update` exits 2 with `Error: sync-check has no doc pair named docs/domains/doc-sync/features/sync-check/SPEC.md. Its doc paths are: domains/doc-sync/features/sync-check/SPEC.md.` — the project-relative spelling every other command and the shell completion produce is refused. `sync-check` over `fx/ref` prints `[missing] added: docs/README.md (declared in the graph, not on disk)` with the project-relative spelling, beside `[ok]` rows spelled relative to the docs directory, as the sync-check SPEC says a row names its document.
    **Expected:** one spelling rule for a document, written once: `--pair` accepts the project-relative and the docs-relative spelling and says which it read; the `[missing]` row spells its document as the other rows do (or the SPEC says why it differs); the #455 identity test no longer strips a prefix; red first over both spellings.
    **Workaround:** pass `--pair` the docs-relative path the error names; read `[missing]` rows with `docs/` stripped.
    **Bead:** `beadloom-w7tn` (filed by the coordinator on 2026-10-28 from the `gy2n` dev agent's hand-off; S5 by the freeze; the S5 queue after the S4 merge; wave shape by `waves`)
    **measured_on:** 2026-10-28 9.0.0 (`f1e1db03`, measured by the `gy2n` dev agent)

515. [2026-10-28] [MEDIUM] a composed file edited together with its shipped template without recomposing leaves its flow-manifest entry stale, `config-check` reads `in sync` and the next `setup-agentic-flow` skips the file as hand-edited

    **Severity:** medium (a false word, measured: `config-check` prints `Agent-config in sync — no blocking drift` over a manifest whose `coordinator.md` entry records a hash the file has not had since `cd553f2a`, and the consequence is measured — the next template change is skipped as a hand edit; the ledger under the S4 freeze because the check's blindness is not a regression of S4 work against `940715cc`, while the stale entry S4 work caused is corrected by `dx3h`'s regeneration)
    **Command:** on a `git archive` export of `de48701e`, measured by the `dx3h` dev agent on 2026-10-28: `setup-agentic-flow` then `setup-rules --refresh` over the unedited export rewrite `.beadloom/flow-manifest.json` line 11 — `.claude/commands/coordinator.md`: `f2d1870c…` → `4cddcec5…`, the file's real sha256 at HEAD; `config-check` on HEAD: `Agent-config in sync — no blocking drift (1 warning(s) — see above); measured by beadloom 9.0.0 from /Users/v.zoologov/beadloom/src/beadloom`, rc 0; a probe line appended to the shipped `coordinator.md.txt` and `checkpoint.md.txt` templates, then `setup-agentic-flow`: `Wrote .claude/commands/checkpoint.md` and `Skipped .claude/commands/coordinator.md (hand-edited)` — the probe reached checkpoint.md only
    **Context:** `cd553f2a` (`dgaq`, 2026-10-26) edited `.claude/commands/coordinator.md` and its shipped template in one commit without recomposing, so the manifest kept the previous hash. The manifest exists to tell Beadloom's own output from a hand edit; an entry that matches neither the file nor the template's composition is a third state the check does not name.
    **Issue:** the check that owns drift says `in sync` over a stale manifest, and the composer then treats a file it wrote as a hand edit and skips every later template change to it — silently, because the skip line is printed by a command nobody runs until the next upgrade.
    **Expected:** rule first (the dev's call recorded for the owner): `config-check` compares each manifest entry's recorded hash against the file on disk and against the template's composition and reports an entry matching neither as drift (`<path>: the manifest records a hash the file does not have — recomposed without the manifest, or hand-edited`; `--fix` recomposes and re-records); a Gate leg or the pre-commit hook names a staged composed file whose manifest entry is not staged beside it; red first with `dgaq`'s shape (template and composed file edited, manifest untouched); the flow-manifest SPEC and the config-check SPEC; this repository's `config-check` quoted before and after; CHANGELOG Fixed line.
    **Workaround:** run `setup-agentic-flow` after any commit that touches a composed file and its template, and commit the manifest with it — `dx3h` does so for the `coordinator.md` entry (option A, the foreign line named in its commit body).
    **Bead:** `beadloom-wrst` (filed by the coordinator on 2026-10-28 from the `dx3h` dev agent's F1; S5 by the freeze; the S5 queue after the S4 merge; wave shape by `waves`)
    **measured_on:** 2026-10-28 9.0.0 (`de48701e`)

514. [2026-10-28] [LOW] the docs-audit leg prints `CLI surface unavailable — command count not audited` to stdout when its reader is called from a plain Python process

    **Severity:** low (a sentence on stdout from a library call, once per docs-audit run; `beadloom ci` does not print it, so the three lines appeared only in the dev agent's measurement script — but a caller of the application layer receives a verdict it cannot read as a row)
    **Command:** `findings_at_base` (`application/gate_base_run.py`, new in `beadloom-5hp4`) called from a plain Python process over a fixture: `CLI surface unavailable — command count not audited` printed three times, once per docs-audit run over the base; `beadloom ci` over the same tree prints it zero times — measured by the `5hp4` dev agent on 2026-10-28 at `2964a069` (hand-off finding d; measured by beadloom 9.0.0 from /Users/v.zoologov/beadloom/src/beadloom)
    **Context:** the docs-audit leg audits the CLI's command count against the documents, and when the command surface is not importable in the calling process it says so on stdout rather than in its report. Under `beadloom ci` the surface is loaded, so the Gate never meets the line; the ownership report's base run runs the same steps from a library call and can.
    **Issue:** a function below the CLI writes a verdict to stdout, where no caller reads it as a row and where it lands inside another command's output; the count the leg did not audit is absent from its report.
    **Expected:** the unaudited count is a row of the docs-audit report that `beadloom ci` and its JSON carry (`cli command count: not run — the CLI surface is unavailable in this process`, wording the dev's call, user-visible), and no function below the CLI prints; red first from a plain Python process; this repository's `beadloom ci` byte-identical; the docs-audit SPEC where it describes the command-count check; CHANGELOG Fixed line.
    **Workaround:** none needed under `beadloom ci`; a library caller ignores the stdout line.
    **Bead:** `beadloom-8ycy` (filed by the coordinator on 2026-10-28 from the `5hp4` hand-off finding (d); S5 by the freeze — not a regression of S4 work; the S5 queue after the S4 merge; wave shape by `waves`)
    **measured_on:** 2026-10-28 9.0.0 (`2964a069`)

513. [2026-10-28] [LOW] the pre-commit hook's active-sync rewrites the ACTIVE.md of a work item the commit does not name and leaves the edit uncommitted in the tree

    **Severity:** low (nothing false: the cell it wrote — `beadloom-ryfg` `ready` → `in progress` in BDL-084's ACTIVE.md — is what the tracker says; the edit is a working-tree change outside the commit's own work item, which the next agent must know to leave out of its commit and which `waves` counts among the paths owned by no bead)
    **Command:** the pre-commit hook on `5hp4`'s commit `2964a069` (`[BDL-083] fix: …`, staging no file under `.claude/development/docs/features/BDL-084/`); afterwards `git status --short` reads ` M .claude/development/docs/features/BDL-084/ACTIVE.md`; `beadloom waves` over the ten frozen members at `2964a069`: `working-tree: failed — 4 path(s) differ from HEAD and are owned by no bead in this plan (… .claude/development/docs/features/BDL-084/ACTIVE.md)`; measured by the `5hp4` dev agent (hand-off section 1 and finding b) and the coordinator on 2026-10-28
    **Context:** active-sync (BDL-053) reconciles every focus document's status cells from the tracker on every commit, so a commit of one work item rewrites the focus documents of all of them. Measured while two work items share one branch (BDL-083 running, BDL-084 created on it): the coordinator set the BDL-084 epic in progress after writing its ACTIVE.md, and the next commit — a BDL-083 fix — carried the correction into the tree.
    **Issue:** a commit's side effect lands in a document the commit does not name, in the working tree only, where it reads as an uncommitted change of someone else's and the shared-medium check names it as unowned.
    **Expected:** rule first (the dev's call recorded for the owner): the hook reconciles the focus document of the work item the commit names (the `[KEY]` prefix of its message, or an ACTIVE.md among its staged paths) and reports the other focus documents whose cells differ from the tracker as one line (`<path>: N cell(s) differ from the tracker, not written by this commit`), leaving the tree as it found it — or every reconcile it writes is named in the hook's output with the path, so the agent knows the edit is the hook's; red first with two work items on one tree; the active-table SPEC and the hook template's description; this repository's hook output quoted before and after; CHANGELOG Fixed line.
    **Workaround:** leave the other work item's ACTIVE.md out of the commit; the coordinator's export commit carries it.
    **Bead:** `beadloom-8etx` (filed by the coordinator on 2026-10-28 from the `5hp4` hand-off finding (b); S5 by the freeze — not a regression of S4 work; the S5 queue after the S4 merge; wave shape by `waves`)
    **measured_on:** 2026-10-28 9.0.0 (`2964a069`)

512. [2026-10-27] [LOW] four shapes of the version reader, measured beside the build backends and present at the S4 base, go to the ledger as one bead over the reader's contract

    **Severity:** low by the S4 freeze (BDL-UX #511): three of the four are false numbers at `940715cc` and would have been S4 before the freeze; none is a regression of S4 work, so they take the ledger, and one bead covers the reader rather than one per shape
    **Command:** `detect_project_version(root)` and `beadloom doctor`, measured by the two dev agents of `beadloom-58j7` (#502) on 2026-10-27 at `65c1230c` and `b657d60d` beside hatchling 1.32.4 and setuptools 84.2.1 (`scratchpad/58j7/findings.py`, `scratchpad/58j7-v/f1`, `edge/`): (F1) a setuptools `attr` over `__version__ = ".".join(["1", "0", str(1 + 1)])` returns `.` where `read_attr` returns `1.0.2`; (F-B) a hatchling backend with `source = "code"` and a `[tool.setuptools.dynamic] version = { attr = "app.__version__" }` beside it, module `1.0.0` then `2.0.0`: hatch builds `2.0.0`, Beadloom reads the setuptools pointer and reports `[ok] Version claim matches: 1.0.0`; (F3) `source = 1` with a path: hatch raises `TypeError`, Beadloom reads `1.0.0` `[ok]`; (F-D) `source = "code"` over a latin-1 module with a coding line: hatch builds `2.0.0`, Beadloom names `could not read src/app/__init__.py (not UTF-8 text)`
    **Context:** the reader takes the string literal at the start of a computed value (F1); an unfollowed hatch source falls through to a pointer of another backend, which `58j7`'s call 7 pinned under `source = "vcs"` and which the brief's two requirements (name the code source; keep the setuptools `attr` unchanged) made unavoidable (F-B, rule first); a non-string `source` is not named (F3); the unread-file reason precedes the unfollowed-source reason (F-D, true but not the deciding reason). All four hold at `940715cc`.
    **Issue:** the version reader's contract is not written anywhere a divergence can be judged against; each shape is judged against the backend anew.
    **Expected:** the reader's contract as a population table generated from a committed test (BDL-084 leg 7, the version reader the first contract), these four shapes in it with the backend's own result beside each; a pointer followed only when it belongs to the declared build backend (rule first, the coordinator's recommendation) — or any pointer followed with the row naming which; a computed value not a literal; a non-string `source` named; the deciding reason first; red first per shape; the doctor SPEC and the agent-prime SPEC; CHANGELOG line.
    **Workaround:** declare the version statically.
    **Bead:** `beadloom-50ns` (filed by the coordinator on 2026-10-27 from the two `58j7` agents' F1, F-B, F3 and F-D; S5 by the freeze; with or after BDL-084 leg 7; the S5 queue after the S4 merge; wave shape by `waves`)
    **measured_on:** 2026-10-27 9.0.0 (`65c1230c`, `b657d60d`)

511. [2026-10-27] [HIGH] the S4 slice of BDL-083 had no exit condition: every landing's mandatory population and findings created at least one new S4 bead, so the slice grew for nine days

    **Severity:** high (a defect of the shipped agentic flow itself, not of a check: the coordinator's rules — every finding an entry and a bead, a false word S4 before the review pass, a population table and findings-outside-the-bead required of every dev — form a loop with no stopping rule; measured on this epic: 180 entries in nine days, three review passes, the S4 queue 4 → 13 beads after the third, six beads over one file in one day each replacing the previous one's SPEC sentences, about 1.5 h of verification per bead regardless of size)
    **Command:** `bd list --all` over BDL-083 on 2026-10-27 at `36e4139d` (open S4 beads: `58j7`, `5hp4`, `7dsh`, `dx3h`, `gy2n`, `ihbb`, `uhbd`, `v3os`, `w2dq`, `x1dl`, `y06r`, `ycv8`); the index rows 479–503 (the version reader moved by #479, #495, #497, #500, #502, #503 in one day); `beadloom waves` at `753f7852` (12 waves for 11 beads behind one running bead)
    **Context:** six causes, named with the owner on 2026-10-27: (1) the exit is defined by the absence of findings while every step generates findings over an unbounded population; (2) the severity rule (a false word is S4) decided membership in the slice, which no rule defined; (3) the correctness standard was emulation of other tools (hatchling 1.32.4, setuptools), which is unbounded and version-bound, instead of a declared reader contract; (4) the unit of work was one finding, so the fixed verification cost dominated and sequential beads rewrote one another's documents; (5) the flow measured every verdict of the tool and nothing about itself (findings per landing, queue length, cost per bead); (6) deferral needed the owner's word while entering the slice was the default — the polarity opposite to the owner's own debt principle (debt is allowed when deliberate and recorded). The owner's ROADMAP item 15 («Стоп-линия», Jidoka: red is fixed at the cause, debt only in a ledger) covers the red side of the same missing rule; this incident is its green side — green that never comes.
    **Issue:** an honest flow with no stopping rule does not terminate; the owner's P0 epic became the longest work in the project's history with no end in sight.
    **Expected:** (a) now, in this epic: S4 frozen by membership (the twelve open S4 beads plus `d5i5` pass 4 and `7bi4`, plus regressions of S4 work measured against `940715cc`); every other finding goes to the ledger by default — this epic's S5 queue or the Stop-line work item — recorded with the same rigour; the exit rule: two consecutive landings without an in-boundary finding open the review pass; (b) shipped, as a work item of its own (`/task-init`, key BDL-084, «Стоп-линия» with two sides): the slice boundary and its finding budget declared in the PLAN and read by `waves` and `landing-check` (a bead outside the boundary refused at landing); a work-in-progress limit per slice that `waves` enforces; the ledger rule for every exemption and every deferred finding (reason, `until`, bead, trace; `ci` red past `until` or on a closed bead); the mutation and sabotage legs of ROADMAP item 15; an `incident` work-item type in `/task-init` whose causes bind to beads; flow sensors in the landing report (findings per landing, open beads per slice, agent minutes per landed bead); the reader contract as a population table generated from a committed test; the three-line principle plus the boundary sentence in the shipped CLAUDE.md core and the `/coordinator` command — checked by Beadloom, not declared.
    **Workaround:** the coordinator's freeze of 2026-10-27, by hand.
    **Bead:** `beadloom-ba9w` for the freeze (the coordinator's own rule, recorded in CONTEXT and PLAN on 2026-10-27); the shipped instrument is the BDL-084 work item, created by `/task-init` on 2026-10-27 (its beads after the owner approves its PLAN)
    **measured_on:** 2026-10-27 9.0.0 (`36e4139d`)

510. [2026-10-27] [LOW] `project_facts.py` grew from 761 to 1 014 lines in one day and holds every manifest reader

    **Severity:** low (size, not a false word; named by the dev agents of #495, #497 and #500 as a split still a candidate)
    **Command:** `wc -l src/beadloom/onboarding/scanner/project_facts.py` at `b0236144` (761), `75b6d3cd` (895), `fe5868d4` (929), `65c1230c` (1 014)
    **Context:** the file carries the readers for pyproject (static, hatch, setuptools), package.json, Cargo.toml, go.mod, Gradle, Maven and the Gemfile, plus the comment removal and the header rule; every version and dependency bead of S4 edited it. The owner agreed on 2026-10-27 that the split is due.
    **Issue:** one module holds nine formats' semantics, so every reader bead serialises on it and its hunks are hard to review.
    **Expected:** one module per manifest format behind the same public names, re-exported from the current import paths (no public-API move, no MAJOR); a move without behaviour change — the population tables of #495–#502 byte-identical before and after, `git diff -M` showing moves; the whole suite green; `lint --strict` clean; the agent-prime SPEC and the onboarding README where they name the file; CHANGELOG line.
    **Workaround:** none needed.
    **Bead:** `beadloom-1dno` (filed by the coordinator on 2026-10-27 from the owner's agreement; S5, after the S4 merge and after `ze7s`)
    **measured_on:** 2026-10-27 9.0.0 (`65c1230c`)

509. [2026-10-27] [LOW] the root node's context bundle is 133 772 tokens, more than one agent reads at once

    **Severity:** low (a size, not a false word; the graph's shape, not a defect of a check)
    **Command:** `beadloom status` at `753f7852`: `Avg bundle size ~34,968 tokens`, `Largest bundle beadloom -- 133,772 tokens`, 148 nodes
    **Context:** `beadloom ctx beadloom` returns the root's bundle; at this size no agent reads it whole, so the root is the one node whose context cannot be used as context. The graph lint has `domain-size-limit` and no rule over bundle size. The owner agreed on 2026-10-27 that the root is split.
    **Issue:** the entry point of the graph is the one node an agent cannot read.
    **Expected:** the Explore role derives the split first (which children the bundle is made of, what each owns, what `ctx beadloom` returns afterwards — a map); a bundle-size rule in the graph lint with a stated limit (the owner's number); the split landed as graph YAML and docs, `beadloom status` quoted before and after, dated; `beadloom prime` byte-identical or its change named; CHANGELOG line.
    **Workaround:** `beadloom ctx <child>` for the area at hand.
    **Bead:** `beadloom-8h3o` (filed by the coordinator on 2026-10-27 from the owner's agreement; S5, after the S4 merge; the Explore derivation may run earlier, read-only)
    **measured_on:** 2026-10-27 9.0.0 (`753f7852`)

508. [2026-10-27] [LOW] a tool installed through pre-commit and configured only in `pyproject.toml` gets no CLAUDE.md line

    **Severity:** low (a missing line, not a false one; the largest adopter effect of #476's rule, by the owner's word)
    **Command:** `beadloom setup-rules --refresh --dry-run` over a project with `.pre-commit-config.yaml` pinning `ruff` and `mypy`, a `[tool.ruff]` and a `[tool.mypy]` table in `pyproject.toml`, and neither tool declared as a dependency — measured by `beadloom-cjwe` as its judgement call 4 (#476, landed `227eab43` on 2026-10-27): no `Linter/formatter` and no `Type checking` line
    **Context:** since #476 a CLAUDE.md tool line names only a tool the project declares, and a `[tool.<name>]` table declares nothing; `.pre-commit-config.yaml` is read by no reader, though each `repo:`/`rev:`/`hooks: id:` entry declares a tool with a version. #488's `tool_configuration.py` already reads the tools' configuration. The owner ruled on 2026-10-27 (question 14).
    **Issue:** a project whose linters live in pre-commit reads as a project with none.
    **Expected:** (1) `.pre-commit-config.yaml` read as a manifest by `declared_dependency_names` — each hook's tool with its `rev:` as the version, the hook ids mapped to tool names as pre-commit's repositories name them; an unparsable file named through #478's `unread_manifests`; (2) a tool `tool_configuration.py` finds configured but no manifest declares gets its line with the source named, e.g. `ruff (lint; configured in pyproject.toml, not declared)` (wording the dev's call, user-visible), and doctor's tool checks read the same facts; red first over the measured project; a population table over the shapes (declared only, configured only, pre-commit only, declared and configured, none) with the CLAUDE.md lines and doctor rows before and after, dated with the `measured by` suffix; this repository's §0.1 byte-identical; the agent-prime SPEC and the doctor SPEC where they list the manifests and the tool lines; CHANGELOG line.
    **Workaround:** declare the tool in a dependency group.
    **Bead:** `beadloom-03px` (filed by the coordinator on 2026-10-27 from the owner's ruling on question 14; S5, dev, first among the S5 reader beads by the owner's word; wave shape by `waves`)
    **measured_on:** 2026-10-27 9.0.0 (`227eab43`)

507. [2026-10-27] [LOW] a go.mod requirement marked `// indirect` supports a `**Tests:**` claim as a direct one does

    **Severity:** low (a declared name read OK where the module itself does not use the tool; the dependency check is right to count it)
    **Command:** `beadloom doctor` over a `go.mod` whose only test-framework line is `github.com/stretchr/testify v1.9.0 // indirect` and a CLAUDE.md claiming `**Tests:** testify` — measured by `beadloom-fn16` as its judgement call 3 (#484, landed `cb78e04f` on 2026-10-27): the claim reads `[ok]`
    **Context:** `go` writes an indirect requirement into go.mod, so it is declared; but a test framework the module uses is imported by the module's own tests and is therefore a direct requirement. The owner ruled on 2026-10-27 (question 12): declared for the dependency check; a Tests claim is supported by a direct requirement only.
    **Issue:** a Tests claim matched only by an indirect requirement reads OK.
    **Expected:** the go.mod reader keeps the `// indirect` mark per requirement; doctor's test-framework sub-check reads OK on a direct requirement and INFO `<module> is required only indirectly — not verified` (wording the dev's call, user-visible) on an indirect-only match; the dependency check unchanged; red first with a go.mod holding one direct and one indirect test module; the agent-prime SPEC where it describes go.mod; CHANGELOG line.
    **Workaround:** none needed; the row names a declared module.
    **Bead:** `beadloom-rv3c` (filed by the coordinator on 2026-10-27 from the owner's ruling on question 12; S5, dev, with or after #506 — one sub-check; wave shape by `waves`)
    **measured_on:** 2026-10-27 9.0.0 (`cb78e04f`)

506. [2026-10-27] [MEDIUM] doctor's test-framework sub-check reads OK for a claim naming any declared dependency

    **Severity:** medium (a false verdict, measured: `**Tests:** click` reads `[ok]` over a project declaring click; the owner's rule, ruled on 2026-10-27 as question 10)
    **Command:** `beadloom doctor` over a `pyproject.toml` declaring `click` and a CLAUDE.md claiming `**Tests:** click` — measured by `beadloom-geso` as its judgement call 3 (#473, landed `d22c1517` on 2026-10-26): `[ok]`
    **Context:** since #473 a declared test-framework name is any dependency in any group of the seven manifests — no list of known frameworks — so a claim naming any declared dependency reads OK. The CLAUDE.md renderer decides its `**Tests:**` line by names since #476, so a list of known test tools exists on one surface and not on the other.
    **Issue:** doctor confirms a test framework the project does not have.
    **Expected:** one list of known test tools written once and read by the renderer and by doctor, enumerated in the agent-prime SPEC; a claim naming a declared tool on the list reads OK; a declared tool not on the list reads INFO `<name> is declared; Beadloom does not know it as a test framework — not verified` (wording the dev's call, user-visible); an undeclared tool keeps #473's row; red first with the measured manifest; a population table over the seven manifests and the four claim shapes (known declared, unknown declared, undeclared, no claim) before and after, dated with the `measured by` suffix; this repository's doctor byte-identical; the doctor SPEC and the agent-prime SPEC where they describe the sub-check and the Tests line; CHANGELOG Fixed line.
    **Workaround:** claim only a real test framework.
    **Bead:** `beadloom-7dsh` (filed by the coordinator on 2026-10-27 from the owner's ruling on question 10; S4, dev, before `d5i5` pass 4; `d5i5` and `7bi4` depend on it; wave shape by `waves`; wave 1 at `2964a069`, claimed 2026-10-28; landed `b6ef3ec0` on 2026-10-28 by the dev agent alone on the tree: `KNOWN_TEST_TOOLS` (26 names over Python, JavaScript, Rust, Go, Ruby and the JVM) in `onboarding/scanner/known_test_tools.py`, read by the renderer's tests line and by doctor's sub-check, enumerated in the agent-prime SPEC with a unit test holding the SPEC table and the code together; a declared name not on the list reads `[info] Test framework claim '<claim>' names <names>, which this project declares and Beadloom does not know as a test framework — not verified.` (the dev's wording); the OK row names only the known declared names; the renderer names every declared known framework with its plugins; 7 scenarios, 31 integration and 31 unit tests, 14 red first; this repository's doctor row and composed CLAUDE.md byte-identical by `cmp`; `fn16`'s scenario 3 now expects the INFO row for `real`; room 17 192 passed over 15 files, gate worktree 17 233 passed, 0 failed; closed)
    **measured_on:** 2026-10-26 9.0.0 (`d22c1517`), 2026-10-28 (`b6ef3ec0`)

505. [2026-10-27] [LOW] the word `owns` means two things on two surfaces: the pre-commit hook's `no node owns` and `waves`'s `documents a node owns`

    **Severity:** low (each surface is true by its own definition; one word carrying two meanings is the defect)
    **Command:** a commit staging the sync-check SPEC and the `@node:sync-check` tests beside one code file — the pre-commit hook printed `1 staged path(s) a node owns, 8 no node owns` (`beadloom-b4ql`'s hand-off F2, 2026-10-26, re-measured by the coordinator with `scope-check --porcelain --since HEAD~1`), while `waves` prints `the documents a node owns`
    **Context:** the scope-check SPEC (line 82) defines a path a node owns as a call site; the wave-plan SPEC speaks of the documents a node owns. The owner ruled on 2026-10-27 (question 7): one definition — a node owns its code and the documents and tests bound to it through `docs:` and `@node:` — written in the scope-check SPEC and used by both surfaces.
    **Issue:** the hook tells a committer that a node's own SPEC and tests belong to no node.
    **Expected:** the definition written once in the scope-check SPEC and quoted by the wave-plan SPEC; the hook's line and `scope-check --porcelain` count bound documents and tests as owned, naming each path's kind (code, document, test, graph YAML); red first over the measured commit shape; the hook template and `cli.md` where they describe the line; a population of staged-path kinds before and after, dated; CHANGELOG line.
    **Workaround:** none needed; the hook does not block on the count.
    **Bead:** `beadloom-ayzi` (filed by the coordinator on 2026-10-27 from the owner's ruling on question 7; S5, dev; the S5 queue after the S4 merge; wave shape by `waves`)
    **measured_on:** 2026-10-26 9.0.0 (`26a87656`)

504. [2026-10-27] [LOW] `waves` does not say which bead of a `Serialised against running work:` row is the running one

    **Severity:** low (a missing word; the ids are sorted like an in-plan row)
    **Command:** `beadloom waves <plan ids>` with one bead in progress outside the plan — `beadloom-dgaq`'s judgement call U5 (#453, landed `cd553f2a` on 2026-10-26): the rows under `Serialised against running work:` print both ids sorted as an in-plan row does
    **Context:** #453 made running work hold wave 1 and print its rows beside the plan's; the row's shape was borrowed from the in-plan rows. The owner ruled on 2026-10-27 (question 3): mark the running bead in the row.
    **Issue:** a reader cannot tell from the row which bead is running.
    **Expected:** the running bead named as such in its row (one wording, user-visible, the dev's call); the in-plan rows byte-identical; red first over `tests/support/work_item_census.py` with one in-progress bead outside the plan; the wave-plan SPEC where it describes the running rows; CHANGELOG line.
    **Workaround:** `bd ready --limit 0` or `bd show` names the running bead.
    **Bead:** `beadloom-nivo` (filed by the coordinator on 2026-10-27 from the owner's ruling on question 3; S5, dev; the S5 queue after the S4 merge; wave shape by `waves`)
    **measured_on:** 2026-10-26 9.0.0 (`cd553f2a`)

503. [2026-10-27] [MEDIUM] the version Beadloom reports from a `pyproject.toml` is the raw text, while the build normalises it by PEP 440 or fails on an invalid one

    **Severity:** medium (false numbers: the CLAUDE.md `**Current version:**` line and doctor's comparison carry a spelling the published package never has, or a fragment no build produces; the owner's rule)
    **Command:** `detect_project_version(root)` under a hatch `path`, measured by `beadloom-9uia` (dev, #500) as F2 and F3 on 2026-10-27 at `65c1230c` with hatchling 1.32.4's own code beside it (`scratchpad/9uia/findings.py`): over `__version__ = "1.0.0-rc1"` hatch builds `1.0.0rc1` and Beadloom reports `1.0.0-rc1`, before and after #500; over `__version__ = """1.0.0"""` hatch's pattern matches `"` and the build fails with `InvalidVersion`, Beadloom reported `1.0.0` before #500 and `"` after it, rendered as `- **Current version:** "`
    **Context:** hatch passes the matched text through `packaging.version.Version` and setuptools normalises a static or dynamic version the same way; Beadloom reports the text it read (#479, #495, #497, #500 each kept it verbatim). `packaging` is not a declared dependency of Beadloom; PEP 440's appendix publishes the canonical regex and the normalisation rules. F3 is also a regression of #500, from one unbuildable number to another.
    **Issue:** a version with a pre-release, post-release, local or `v` spelling, or an invalid one, is reported as written, not as built.
    **Expected:** every version Beadloom reads from a `pyproject.toml` (the static `[project] version`, a hatch `path`, a setuptools `attr`) is reported in PEP 440 normal form as the build reports it, and a text PEP 440 does not accept is named through #495's row (dynamic) or #479's static reading with a reason that says so (wording the dev's call, user-visible), never rendered; `package.json` and `Cargo.toml` untouched; red first with the two measured modules; a population table over PEP 440 shapes (pre-release spellings, post, dev, local, a leading `v`, whitespace, an epoch, upper-case `RC`, a dangling `-`, a triple-quoted literal under hatch and under setuptools, a non-version text) with hatch's and setuptools' own results beside each, the doctor row and the CLAUDE.md line before and after, dated with the `measured by` suffix, before measured against `65c1230c`'s src; this repository's doctor and `setup-rules --refresh --dry-run` byte-identical; the doctor SPEC item 1 and the agent-prime SPEC where they describe the version read; CHANGELOG Fixed line. Owner question 21: the PEP's regex and rules in-house (the coordinator's assumption, no new dependency), or `packaging` declared as a dependency — the same visible result either way, so the bead is not held for the answer.
    **Workaround:** write the version in its PEP 440 normal form.
    **Bead:** `beadloom-uhbd` (filed by the coordinator on 2026-10-27 from `9uia`'s F2 and F3; S4, dev, before `d5i5` pass 4; `d5i5` and `7bi4` depend on it; wave shape by `waves`; the owner ruled on 2026-10-27, question 21: `packaging` declared as a dependency and `packaging.version.Version` used — the code hatch and setuptools use — not an in-house PEP 440 copy; wave 1 by `waves` over the six remaining members at `e09b704b` after `ihbb` closed, claimed and launched 2026-10-28; landed `4af34c56` (14 files) and `34792412` (two READMEs reworded after the first commit's gate read `1.0.0` and `PEP 440` in their sentences as stale facts — the `docs-audit` leg) on 2026-10-28 by the dev agent alone on the tree: every `pyproject.toml` version — static, hatch `path`, setuptools `attr`, `[tool.poetry]` — reported in PEP 440 normal form through `packaging.version.Version`, `packaging>=24.2` declared (hatchling's own floor; `uv.lock` gained the two `packaging` lines and nothing else); a text PEP 440 refuses named through #479's static row or #495's dynamic row with the reason ``the version `<text>` … is not a PEP 440 version``, never rendered, and it stops the reading order; doctor's claim read in full (`[vV]?\d\S*`, not only `X.Y.Z`) and matched against the normal form in any spelling; `package.json` and `Cargo.toml` untouched and guarded; 91 tests (59 unit, 26 integration, 6 scenarios) red first — `55 failed, 36 passed` against HEAD's source with a pass-through stub; 59 shapes in a population table with hatchling's, setuptools' and poetry-core's own results beside each, 52 changed; this repository's doctor, prime and `setup-rules --refresh --dry-run` byte-identical; release harness 22 of 22 on a wheel built from the tree; green in a clean room over 14 files (17 344 passed, 191 skipped, 12 xfailed, 0 failed), the gate worktree at `34792412` `ci` rc 0 with `beadloom-uhbd owns no finding` and nine parts 17 385 passed, 150 skipped, 12 xfailed, 0 failed; closed 2026-10-28; fourteen calls in CONTEXT; findings F1 and F2 filed as #522 and #523, F3 is owner question 22 (rule first, not blocking): hatchling 1.32.4 normalises the version in its file names and `.dist-info` but keeps the written text in `METADATA`'s `Version:` field (`original_version`, `metadata/spec.py`), while setuptools and poetry-core normalise `METADATA` too — so under hatch `1.0.0-rc1` builds a wheel named `1.0.0rc1` with METADATA `1.0.0-rc1`; the owner confirms the normal form as the reading of `as the build reports it` under hatch, or asks for hatch's METADATA text)
    **measured_on:** 2026-10-27 9.0.0 (`65c1230c`), 2026-10-28 (`34792412`, the dev agent)

502. [2026-10-27] [MEDIUM] under a hatch `source = "code"` Beadloom reads the first `__version__` statically, while hatch executes the module

    **Severity:** medium (a false number: over a module hatch executes, the first literal is the build's version only by coincidence, and the number reaches doctor's version row and the CLAUDE.md `**Current version:**` line; the owner's rule)
    **Command:** `detect_project_version(root)` over a `pyproject.toml` with `dynamic = ["version"]` and `[tool.hatch.version]` / `source = "code"` / `path = "src/app/__init__.py"`, the module holding `__version__ = "1.0.0"` then `__version__ = "2.0.0"`, measured by `beadloom-9uia` (dev, #500) as F1 on 2026-10-27 at `65c1230c` with hatchling 1.32.4's own `CodeSource` beside it (`scratchpad/9uia/findings.py`): hatch builds `2.0.0`, Beadloom reports `1.0.0` before and after #500
    **Context:** hatch's `source = "code"` executes the module and reads the `__version__` (or the `expression`) it leaves, so the version may be computed, reassigned or imported. #500's call 6 kept the pre-#500 reading (the first `__version__` string literal) for a `source` other than `regex`. Beadloom does not execute project code, so the honest reading is none.
    **Issue:** a project whose version hatch computes gets a literal Beadloom found in the file.
    **Expected:** a `[tool.hatch.version]` with `source = "code"` is named through #495's row with a reason that says hatch executes the module and Beadloom does not (wording the dev's call, user-visible); the same for any other `source` Beadloom does not follow (`env`, `vcs`, a plugin), with or without a `path`, checked against what #495's no-pointer reason already says for them; `source = "regex"`, an empty `source` and a setuptools `attr` unchanged byte for byte; red first with the measured module; a population table over the `source` values with hatch's own result beside each, the doctor row and the CLAUDE.md line before and after, dated with the `measured by` suffix, before measured against `65c1230c`'s src; this repository's doctor and `setup-rules --refresh --dry-run` byte-identical; the doctor SPEC item 1 and the agent-prime SPEC where they describe the hatch path; CHANGELOG Fixed line.
    **Workaround:** none; the number is wrong whenever the module computes.
    **Bead:** `beadloom-58j7` (filed by the coordinator on 2026-10-27 from `9uia`'s F1; S4, dev, before `d5i5` pass 4; `d5i5` and `7bi4` depend on it; wave shape by `waves`; wave 1 at `65c1230c`, claimed 2026-10-27; landed `b657d60d` by the first dev agent (a hatch `source` other than `regex` named, not read — `[tool.hatch.version] sets source "code", which executes the module for its version, and Beadloom does not execute project code`, one wording per source; an empty source named as refused by hatch; #495's no-pointer reason replaced for a hatch table naming a non-regex source; 39 tests red first; population 23 rows, 16 changed, hatchling's own result beside each), the agent stopped by the owner's pause during the gate parts; verified by a second dev agent on 2026-10-27 (RED re-proved against `65c1230c`'s src: 23 failed, 16 guards; the population byte-identical; twelve calls judged, call 9's count corrected from four pre-existing unformatted hunks to two; clean room green over 11 files, 17 104; gate worktree 17 145 passed in nine parts, `beadloom ci` rc 0; no fix commit needed), closed on `b657d60d`)
    **measured_on:** 2026-10-27 9.0.0 (`65c1230c`), 2026-10-27 (`b657d60d`)

501. [2026-10-27] [LOW] a bare setuptools `attr = "VERSION"` is looked up at `src/VERSION/__init__.py`, a path setuptools never reads

    **Severity:** low (the row is true of the two files it names and the verdict is `not verified`; the reason names a lookup setuptools never makes, so a project keeping `VERSION` in its root `__init__.py` gets the row instead of its version — owner question 20 asks whether a true row naming a lookup that cannot succeed is a false word, which would make it S4)
    **Command:** `beadloom doctor` over a `pyproject.toml` with `dynamic = ["version"]` and `[tool.setuptools.dynamic]` / `version = { attr = "VERSION" }`, measured by `beadloom-acev` (dev, #497) as F4 on 2026-10-27 at `fe5868d4` (population row `bare attr VERSION`): `[info] CLAUDE.md claims version 1.0.0; pyproject.toml declares a dynamic version Beadloom did not follow (neither src/VERSION/__init__.py nor VERSION/__init__.py exists) — not verified.`
    **Context:** setuptools' `read_attr` splits a bare `attr` into module `__init__` and the attribute, so it reads the package directory's `__init__.py` (under `src/` or the root) for `VERSION`. Beadloom's reader (#495, #497 kept the lookup as a deliberate call) takes the whole string as a module path and looks for `src/VERSION/__init__.py` or `VERSION/__init__.py`.
    **Issue:** the reason names two files setuptools would never read; the files setuptools reads are never looked at.
    **Expected:** a bare `attr` looked up as setuptools does — the root or `src/` `__init__.py` for the named attribute; red first with a root `__init__.py` holding `VERSION = "1.0.0"`; the reason for an absent root module names the files setuptools would read; a population row before and after, dated with the `measured by` suffix; the agent-prime SPEC where it names the two lookups; CHANGELOG line.
    **Workaround:** name the package in the `attr` (`app.VERSION`).
    **Bead:** `beadloom-ycv8` (filed by the coordinator on 2026-10-27 from `acev`'s F4; re-ranked S4 by the owner's ruling of 2026-10-27 (question 20: a true row naming a lookup setuptools never makes is a false description); P1, before `d5i5` pass 4; `d5i5` and `7bi4` depend on it; one more shape to measure first — for `attr = "app.about.VERSION"` setuptools reads `app/about.py` as well as `app/about/__init__.py`, while Beadloom answers `neither … exists` over an existing `about.py` (#497 call 8), the same class; wave 1 by `waves beadloom-ycv8` at `8eb935bb` after `y06r` closed, alone; re-measured by the coordinator at `8eb935bb` over `scratchpad/ycv8-f/bare1` and `about1`, claimed and launched 2026-10-28; landed `4aefb72c` on 2026-10-28 by the dev agent alone on the tree (12 files, +1195 −32: a new module `scanner/setuptools_attr.py` looks the `attr` module up as setuptools' `read_attr` / `_find_module` / `find_package_path` do — a bare `attr` names the module `__init__`, the path is the most specific `package-dir` mapping else `src/` when setuptools' discovery default applies else the root, `<path>.py` tried before `<path>/__init__.py` and only the first present read, an absent module named by setuptools' two candidates (`neither __init__.py nor __init__/__init__.py exists` for a bare `attr`), a path outside the project named by its first candidate; `project_facts.py` calls it; 73 tests, 43 red first over three new files and one import failure (unit reader cells 37, unit lookup 24, doctor integration 6, 6 scenarios); the population table 37 cells (a bare `attr`, `app.VERSION`, `app.about.VERSION`, `package-dir` in its four spellings, `packages` / `py-modules` / `find`) against setuptools 84.2.1's own `read_attr` and `prepare_metadata_for_build_wheel`, at `5d55efbc` before and `4aefb72c` after: 12 of 37 cells gave setuptools' number (or none where setuptools fails) before and 36 of 37 after, 32 cells changed and 5 byte-identical, 7 before-cells a false number or a false OK, the one cell left differing the `../outside` path #495 call 9 refuses — recounted row by row by the coordinator from `scratchpad/ycv8/pop/compact.txt`, and the hand-off's numbers hold; this repository's `prime` and `setup-rules --refresh --dry-run` byte-identical, `doctor` and `config-check` identical once the instrument path is normalised; the doctor SPEC rule, paragraph and 22-row table, the agent-prime SPEC paragraph, the onboarding README, one CHANGELOG `Fixed` line; two pairs attested after the last edit; `docs audit` 107 verified mentions); green in a clean room over 12 files (17 728 passed, 191 skipped, 12 xfailed, 0 failed), the gate worktree at `4aefb72c` `ci` rc 0 with `beadloom-ycv8 owns no finding`, nine parts 17 769 passed, 150 skipped, 12 xfailed, 0 failed (self_check + release 490 s); closed 2026-10-28; fifteen calls in CONTEXT; F1 (a manifest setuptools refuses still gives a version) folded into #481 by ruling 11; F2 (a silent `python -m` run) → #530)
    **measured_on:** 2026-10-27 9.0.0 (`fe5868d4`), 2026-10-28 (`8eb935bb` by the coordinator over `scratchpad/ycv8-f/bare1` and `about1`: `neither … exists`; `5d55efbc` before and `4aefb72c` after by the dev agent over 37 cells against setuptools 84.2.1; `4aefb72c` by the coordinator over `bare1` and `about1`: `[ok] Version claim matches: 1.0.0`)

500. [2026-10-27] [MEDIUM] under a hatch `path` the dynamic version reader reads the module by Beadloom's rule, not hatch's default pattern

    **Severity:** medium (three false numbers: the version hatch builds and the version Beadloom reports differ, or Beadloom reports a version hatch cannot build, and the number reaches doctor's version row and the CLAUDE.md `**Current version:**` line; the owner's rule)
    **Command:** `detect_project_version(root)` and `beadloom doctor` over a `pyproject.toml` with `dynamic = ["version"]` and `[tool.hatch.version]` / `path = "src/app/__init__.py"`, measured by `beadloom-acev` (dev, #497) as F1–F3 on 2026-10-27 on `75b6d3cd`'s src and on the tree at `fe5868d4`: over `VERSION = "1.0.0"` then `__version__ = "9.9.9"` the version is `9.9.9` and doctor reads `[warn] Version drift: CLAUDE.md claims 1.0.0, this project declares 9.9.9` while hatch builds `1.0.0` (population row `hatch, both names, either order`); over `__version__ = "v1.0.0"` the version is `v1.0.0` while hatch builds `1.0.0`; over `__version__: str = "1.0.0"` or an indented assignment the version is `1.0.0` while hatch's pattern matches nothing and the build fails
    **Context:** hatchling 1.32.4's `DEFAULT_PATTERN` (`hatchling/version/core.py`, read by `acev`) is `(?i)^(__version__|VERSION) *= *(['"])v?(?P<version>.+?)\2`, applied with `re.search` and MULTILINE: either name, case-insensitive, the first in file order, an optional `v` stripped, no annotation, no indentation. Beadloom's hatch `path` reader (#495, unchanged by #497 — its call 6 kept `__version__` only) reads the first `__version__` assignment, keeps a `v` prefix and accepts an annotation or indentation. #498 had carried hatch's `VERSION =` as a source named and not followed; `acev` measured it as a false number, so that shape moves here and #498 keeps the custom `pattern`, pdm, flit and setuptools `file:` (owner question 19 confirms the move). Entry 497's Expected said hatch's default reads `__version__`; it reads `VERSION` too — the coordinator's imprecision, corrected in that entry.
    **Issue:** a project whose hatch build reads one number gets another from doctor and CLAUDE.md, or gets a number its build cannot produce.
    **Expected:** under a hatch `path` the module is read as hatch's default pattern reads it — either name, case-insensitive, the first in file order, `v` stripped, only an unannotated unindented assignment at column 0 with a quoted literal — and a module the pattern matches nowhere is named through #495's row with a reason that says so (its wording proposed by the dev and recorded as a user-visible call for the owner to confirm, like every wording of this chain); a setuptools `attr` keeps #497's reading (the named attribute, an annotation allowed, a chain read); red first with the three measured modules; a population table over the hatch shapes (both names in either order, a `v` prefix, an annotation, indentation, a lower-case `version =`; a custom `pattern` left to #498) with the doctor row and the CLAUDE.md line before and after, dated with the `measured by` suffix, before measured against `fe5868d4`'s src; this repository's doctor and `setup-rules --refresh --dry-run` byte-identical; the doctor SPEC item 1 and the agent-prime SPEC where they describe the hatch path; CHANGELOG Fixed line.
    **Workaround:** keep one unannotated `__version__ = "<version>"` at column 0 as the module's only version assignment, with no `v` prefix.
    **Bead:** `beadloom-9uia` (filed by the coordinator on 2026-10-27 from `acev`'s F1–F3; S4, dev, before `d5i5` pass 4; `d5i5` and `7bi4` depend on it; the no-match wording a user-visible call for the owner to confirm; wave shape by `waves`; wave 1 of the four at `fe5868d4`, claimed 2026-10-27; landed `65c1230c` — a hatch `path` read as hatchling 1.32.4's `DEFAULT_PATTERN` reads it (either name in any case, first in file order, `v` or `V` stripped, column 0, spaces only, a quoted literal of at least one character), a module it matches nowhere named `no line of <path> matches hatch's default version pattern`, a non-empty custom `pattern` named, a `source` other than `regex` left as it was (→ #502), the byte-order mark kept as hatch keeps it (#479's expectation flipped), a setuptools `attr` byte-identical; 53 tests red first, 19 existing updated; population 42 rows, 27 changed, hatch's own result beside each; this repository's doctor and `setup-rules --refresh --dry-run` byte-identical; gate worktree 17 106 passed in nine parts, `beadloom ci` rc 0)
    **measured_on:** 2026-10-27 9.0.0 (`75b6d3cd`'s src, `fe5868d4`), 2026-10-27 (`65c1230c`)

499. [2026-10-27] [LOW] `version_surface.py` carries a second `__version__` reader that rejects an annotated assignment

    **Severity:** low (two readers of one line that may disagree on whether the project declares a version; by reading, not measured)
    **Command:** none yet — found by `beadloom-eeje` (dev, #495) as F4 on 2026-10-27 at `75b6d3cd` by reading `src/beadloom/doc_sync/version_surface.py`: its regex for a module's `__version__` line does not accept an annotation (`__version__: str = "1.0.0"`), while #495 made the project-facts dynamic reader read the module's first `__version__` assignment with an annotation allowed.
    **Context:** doctor's version row and the CLAUDE.md `**Current version:**` line read the version through `project_facts`; `docs audit`'s version fact and the version-surface drift check read it through `version_surface`. One module line, two readers.
    **Issue:** a module holding an annotated `__version__` may be a declared version to doctor and no version to the version surface.
    **Expected:** measured first — the version-surface command over a module with the annotated assignment, quoted before and after with the `measured by` suffix; if the two readers disagree, one reader shared by both or two that accept the same shapes, red first with the annotated module; a population table over #495's `__version__` shapes (string literal, annotated, number, call, f-string, empty string, absent) read by both readers before and after; the doc-sync SPEC where it describes the version surface and the agent-prime SPEC where it describes the dynamic reader; CHANGELOG line.
    **Workaround:** write `__version__ = "…"` without an annotation.
    **Bead:** `beadloom-mfzk` (filed by the coordinator on 2026-10-27 from `eeje`'s F4; S5, dev; the S5 queue after the S4 merge; wave shape by `waves`)
    **measured_on:** not measured; read at `75b6d3cd` on 2026-10-27

498. [2026-10-27] [LOW] dynamic version sources Beadloom names but does not follow

    **Severity:** low (every row true since #495; following more backends is a reader feature, which the epic's no-new-feature rule keeps out of BDL-083 unless the owner decides otherwise)
    **Command:** `beadloom doctor` over the dynamic fixtures of `beadloom-eeje`'s population (dev, #495, F2 and F3 on 2026-10-27 at `75b6d3cd`): a hatch `path` module holding `VERSION = "1.0.0"` and no `__version__` reads `[info] CLAUDE.md claims version 1.0.0; pyproject.toml declares a dynamic version Beadloom did not follow (src/app/__init__.py assigns no __version__) — not verified.`; pdm `source = "file"`, flit's module, setuptools `file:` and a hatch `pattern` read the no-pointer reason `build backend <b>, and Beadloom follows only a [tool.hatch.version] path or a [tool.setuptools.dynamic] attr`
    **Context:** hatch's default pattern reads `__version__` or `VERSION`, case-insensitive, and a project may set its own `pattern`; pdm, flit and setuptools each read a version from a file or module of their own. #495 named every one of them truthfully and followed none, under the epic's rule. 2026-10-27, at the `acev` landing: hatch's default-pattern shape left this entry for #500 (a false number); at the `9uia` landing: since #500 a non-empty custom `pattern` is named by its own reason (`[tool.hatch.version] sets its own pattern, and Beadloom reads a hatch path only by hatch's default pattern`) instead of being read by the default, and a hatch `source = "code"` is #502, not this entry.
    **Issue:** a project whose backend reads its version from a file Beadloom does not follow gets an INFO row for a version it declares.
    **Expected:** if taken — each shape followed as its backend documents (hatch's default pattern and a custom `pattern` with a `version` group, pdm's file, flit's module, setuptools' file read as a stripped string), red first per shape, a population table before and after with the doctor row and the CLAUDE.md line, dated; the doctor SPEC and the agent-prime SPEC where they list what is followed; CHANGELOG line. If not taken — the entry closes as a roadmap item with the owner's word recorded.
    **Workaround:** none needed; the row is true.
    **Bead:** `beadloom-xslf` (filed by the coordinator on 2026-10-27 from `eeje`'s F2 and F3; S5, dev or roadmap by the owner's word at the S5 queue; wave shape by `waves`)
    **measured_on:** 2026-10-27 9.0.0 (`75b6d3cd`)

497. [2026-10-27] [MEDIUM] the dynamic version reader reads `__version__` whatever attribute the setuptools `attr:` names

    **Severity:** medium (a false number: the version reaches doctor's version row and the CLAUDE.md `**Current version:**` line, so a claim of `1.0.0` is reported as drift against `9.9.9`, a number the manifest never declared, and a claim of `9.9.9` as a match; the owner's rule)
    **Command:** `detect_project_version(root)` over a `pyproject.toml` with `dynamic = ["version"]`, `[tool.setuptools.dynamic]` / `version = { attr = "app.VERSION" }` and `src/app/__init__.py` holding `__version__ = "9.9.9"` and `VERSION = "1.0.0"`, measured by `beadloom-eeje` (dev, #495) as F1 on 2026-10-27 on `38d1abcf`'s src and on the tree with its change applied (landed `75b6d3cd`): `9.9.9` both times
    **Context:** `_dynamic_python_version` (`src/beadloom/onboarding/scanner/project_facts.py`) resolves the `attr:`'s module path and reads the module's first `__version__` assignment; the attribute's name is never compared. Closed entry 57 (BDL-027) is where the dynamic reader was added; #479 and #495 made it name what it could not read or follow.
    **Issue:** the project declares its version in `VERSION`, and Beadloom reports `__version__`.
    **Expected:** the attribute the `attr:` names is the one read — its last dotted component — and a module whose attribute is absent is named through #495's row (`<path> assigns no VERSION`); hatch's `path` keeps reading `__version__` (hatch's own default; a hatch `pattern` stays unfollowed and named, #498) — hatch's default reads `VERSION` too, the coordinator's imprecision, corrected 2026-10-27 at the `acev` landing (#500); red first with the measured module; a population table over attribute names (`__version__`, `VERSION`, `version`, a dotted attr into a submodule, an attr whose name is absent, both names present in either order) with the doctor row and the CLAUDE.md line before and after, dated with the `measured by` suffix, before measured against `75b6d3cd`'s src; this repository's doctor and `setup-rules --refresh --dry-run` byte-identical; the doctor SPEC item 1 and the agent-prime SPEC where they describe the dynamic reader; CHANGELOG Fixed line.
    **Workaround:** name `__version__` in the `attr:`.
    **Bead:** `beadloom-acev` (filed by the coordinator on 2026-10-27 from `eeje`'s F1; S4, dev, before `d5i5` pass 4; `d5i5` and `7bi4` depend on it; wave shape by `waves`; wave 1 of the four at `75b6d3cd`, claimed 2026-10-27; landed `fe5868d4` — the `attr`'s last dotted component is the attribute read, #495's three reasons name it (`<path> assigns no <attr>`, `<attr> in <path> is not a string literal`, `<attr> in <path> is an empty string`, byte-identical when the attribute is `__version__`), a chained assignment read under a setuptools `attr` as setuptools' `StaticModule` reads it, a hatch `path` unchanged; 36 tests red first; population 35 rows, 23 changed; this repository's doctor and `setup-rules --refresh --dry-run` byte-identical; gate worktree 17 054 passed in nine parts, `beadloom ci` rc 0)
    **measured_on:** 2026-10-27 9.0.0 (`38d1abcf`'s src, `75b6d3cd`), 2026-10-27 (`fe5868d4`)

496. [2026-10-27] [LOW] a `Cargo.toml` inheriting its version from the workspace is reported as `could not read … (version is not a string)`

    **Severity:** low (the verdict is INFO, not verified, and the reason names the shape it met; ranked S5 by the coordinator pending owner question 18 — whether `could not read Cargo.toml` over a file that was read, with a value of the wrong type, is a false word, in which case S4 before `d5i5` pass 4)
    **Command:** `beadloom doctor` over a `Cargo.toml` with `version = { workspace = true }` or `version.workspace = true` under `[package]`, with `**Current version:** 1.0.0` in CLAUDE.md, measured by `beadloom-k33s` (dev, #479) as F2 on 2026-10-27 at `177ef466` (population-table rows `Cargo: version = { workspace = true }` and `Cargo: version.workspace = true`): `[info] CLAUDE.md claims version 1.0.0; Beadloom could not read Cargo.toml (version is not a string) — not verified.`; before #479 both read `this project declares none …`
    **Context:** #479 gave the version reader one walk and the reason `version is not a string` for a number, a float, a table and null (its call 3). Cargo declares an inherited version as a table whose value lives in `[workspace.package]` of the same file or of the workspace root's `Cargo.toml`; the reader stops at the table.
    **Issue:** a Rust workspace member declares its version through the workspace, and the row says the version is not a string.
    **Expected:** the version read from `[workspace.package].version` when `[package].version` inherits it, in the same file and in a workspace root above the package (the walk bounded to the project root); when that table is absent or not read, a row naming the inheritance Beadloom did not follow, not `is not a string`; red first with the two measured manifests; a population table over the inheritance shapes (same file, parent file, absent table, workspace version not a string); the CLAUDE.md `**Current version:**` line the same way; the doctor SPEC and the agent-prime SPEC where they list the reasons; CHANGELOG line.
    **Workaround:** write the version into `[package]` directly.
    **Bead:** `beadloom-ihbb` (filed by the coordinator on 2026-10-27 from `k33s`'s F2; S5, dev; re-ranked S4 by the owner's ruling of 2026-10-27 (question 18: `could not read` over a file that was read is a false word); P1, before `d5i5` pass 4; `d5i5` and `7bi4` depend on it; wave shape by `waves`; wave 1 at `661e2a4a` after `gy2n` closed; claimed and launched 2026-10-28; landed `e09b704b` on 2026-10-28 by the dev agent alone on the tree (12 files: the inheritance followed to `[workspace.package].version` in the same file — the project root's `Cargo.toml` is the only one read, so the bound is that file; an unfollowed inheritance named at INFO with three reasons — no table found, the table declares no version, its version not a string; `InheritedVersion` beside `UnfollowedVersion`; the CLAUDE.md line renders the followed version; verdict levels and exit codes unchanged; 40 tests and 5 scenarios red first; 16 shapes in a population table, 10 changed; this repository's doctor, prime and refresh byte-identical); green in a clean room over 12 files (17 253 passed, 0 failed), the gate worktree at `e09b704b` `ci` rc 0 with `beadloom-ihbb owns no finding` and nine parts 17 294 passed, 150 skipped, 12 xfailed, 0 failed; closed 2026-10-28; thirteen calls in CONTEXT; findings F1 and F3 filed as #520 and #521, F2 is #448)
    **measured_on:** 2026-10-27 9.0.0 (`177ef466`), 2026-10-28 (`e09b704b`, the dev agent)

495. [2026-10-27] [MEDIUM] the version row reads `this project declares none` over a `pyproject.toml` that declares a dynamic version Beadloom does not follow

    **Severity:** medium (a false word in a doctor INFO row — `this project declares none in pyproject.toml, package.json or Cargo.toml` over a manifest that declares `dynamic = ["version"]`; the owner's rule; the class of #479 one step further: #479 named a manifest not read, a dynamic declaration not followed still falls into the declares-none row)
    **Command:** `beadloom doctor` over a `pyproject.toml` with `dynamic = ["version"]` and `[tool.hatch.version]` / `path = "src/app/__init__.py"` naming a file that does not exist, and over the same with the module holding `__version__ = 1`, with `**Current version:** 1.0.0` in CLAUDE.md, measured by `beadloom-k33s` (dev, #479) as F1 on 2026-10-27 at `177ef466` with its population script (rows `hatch: file absent` and `hatch: __version__ = 1`): `[info] CLAUDE.md claims version 1.0.0; this project declares none in pyproject.toml, package.json or Cargo.toml — not verified.`, before and after #479 alike. By reading the code, not measured: `dynamic = ["version"]` with no `[tool.hatch.version]` and no `[tool.setuptools.dynamic]` table (setuptools-scm, flit, pdm) reads the same row.
    **Context:** `_dynamic_python_version` (`src/beadloom/onboarding/scanner/project_facts.py`) follows a hatch `path` and a setuptools `attr:` to a module (this line first said `attr:`/`file:`; `eeje` measured `file:` as never followed — the coordinator's error, corrected 2026-10-27) and reads a string-literal `__version__`; every other outcome is the answer for a manifest that declares no version. #479's call 5 recorded `a __version__ that is no string literal still declares none` as a judgement; this entry revisits it. Closed entry 57 (BDL-027) is where the dynamic reader was added.
    **Issue:** the project declares its version — dynamically — and the row says it declares none.
    **Expected:** the version row tells three cases apart and names each: a manifest read that declares no version (the old row, byte-identical), a manifest not read (#479's row, byte-identical), and a dynamic version declared and not followed — a new row naming the manifest, the backend or the module path and the reason (the module missing, `__version__` not a string literal, no table Beadloom follows); the CLAUDE.md `**Current version:**` line renders nothing in that case (#183); red first with the measured hatch fixtures; a population table over the dynamic shapes (hatch path missing / not a string literal / no `__version__` line; setuptools `attr:` and `file:` the same; `dynamic` with no table; pdm, flit and setuptools-scm manifests), the doctor row and the CLAUDE.md line before and after, dated with the `measured by` suffix; this repository's doctor and `setup-rules --refresh --dry-run` byte-identical; the doctor SPEC item 1 and the agent-prime SPEC where they describe the version reader; CHANGELOG Fixed line.
    **Workaround:** write the version into `[project]` as a string.
    **Bead:** `beadloom-eeje` (filed by the coordinator on 2026-10-27 from `k33s`'s F1; S4, dev, before `d5i5` pass 4; `d5i5` and `7bi4` depend on it; wave shape by `waves`; wave 1 of the four at `177ef466`, claimed 2026-10-27; landed `75b6d3cd` — a dynamic version declared and not followed is carried by the new `UnfollowedVersion(manifest, reason)` from `unfollowed_dynamic_version(root)` and doctor's row reads `CLAUDE.md claims version <claim>; pyproject.toml declares a dynamic version Beadloom did not follow (<reason>) — not verified.`, seven reasons, the two older rows byte-identical; the module read for its first `__version__` assignment, an annotation allowed, only a string literal a version (#479's call 5 revisited; its agent-prime SPEC sentence replaced); a population of 38 rows, 28 changed; 55 tests; three pairs attested after the last code edit; 17 018 passed in nine parts in the gate worktree; closed 2026-10-27; seventeen judgement calls in CONTEXT; its F1 is #497, F2 and F3 #498, F4 #499, F5 a shape of #487)
    **measured_on:** 2026-10-27 9.0.0 (`177ef466`), 2026-10-27 (`75b6d3cd`)

494. [2026-10-27] [LOW] the doctor refusal over a missing index carries no `measured by` suffix

    **Severity:** low (the class of #374: a verdict that does not name the instrument that produced it; two beadloom binaries share this machine and a refusal from the wrong one reads the same)
    **Command:** `beadloom doctor` over an empty directory, run by `beadloom-k2zt` (tech-writer, #477) on 2026-10-27 at `c311f6ca`: stderr `Error: database not found. Run `beadloom reindex` first.`, rc 1, stdout empty — no `measured by beadloom 9.0.0 from …` suffix; after an index exists every doctor verdict carries one (`Doctor: 11 check(s) clean; measured by beadloom 9.0.0 from /Users/v.zoologov/beadloom/src/beadloom` over an empty `create_schema` index, same run)
    **Context:** #374 made the suffix the rule for every verdict after a day of measurements taken with the released binary instead of the tree's. The refusal is printed in `index_ops.py` (lines 167–169 at `c311f6ca`) before the instrument line is built. #477 wrote the refusal into the doctor SPEC as the code prints it. 2026-10-27, from the BDL-084 Explore run: `beadloom impact … --section`, `beadloom prime` and `beadloom mutation` print no `measured by` suffix either — the same class, appended here under the S4 freeze.
    **Issue:** the one doctor line a user sees on a fresh clone is the one that does not say which beadloom printed it.
    **Expected:** the refusal ends with the suffix, measured on this machine's two binaries; red first over an empty directory; the early refusals of the other index-reading commands (status, ctx, why, search, graph, `lint --no-reindex`, sync-check) measured for the suffix as a table and fixed where the same opener prints them; the doctor SPEC sentence about the refusal restated with the suffix; CHANGELOG line
    **Workaround:** run `beadloom --version` beside it.
    **Bead:** `beadloom-4hwm` (filed by the coordinator on 2026-10-27 from `k2zt`'s F3; S5, dev; the S5 queue after the S4 merge; wave shape by `waves`)
    **measured_on:** 2026-10-27 9.0.0 (`c311f6ca`)

493. [2026-10-27] [LOW] `beadloom doctor` dies in `open_db` with a raw traceback over a locked, empty or old-schema index

    **Severity:** low (no verdict rather than a false one: a traceback, no check row, no closing line; the NOT_RUN rows `mgux` added inside `run_checks` are never reached from the CLI)
    **Command:** `beadloom doctor` over a rollback-journal index another process holds under `BEGIN EXCLUSIVE`, run by `beadloom-k2zt` (tech-writer, #477) on 2026-10-27 at `c311f6ca`: rc 1, a raw traceback ending `db.py line 348, in open_db` / `sqlite3.OperationalError: database is locked`, no row, no `Doctor:` line (`scratchpad/k2zt/m9-locked-cli.txt`); over a zero-byte `.beadloom/beadloom.db`: `sqlite3.OperationalError: no such table: nodes` (`m5-zero.txt`); over an index whose `code_symbols` table lacks the `annotations` column: a traceback out of `_check_file_owner` (`m10-noann.txt`)
    **Context:** `beadloom-mgux` (S4R, closed) made `run_checks` read a locked index as `not read` and return NOT_RUN rows; the CLI opens the index in `open_db` before `run_checks` and dies there. #477 wrote the three shapes into the doctor SPEC as what the code does, so the document is true and the behaviour is the defect.
    **Issue:** three ways an index can fail to answer end in a Python traceback instead of a doctor row.
    **Expected:** every way the index fails to open or to answer a check ends in one verdict line naming the index path and the reason, with the `measured by` suffix, rc 1, no traceback — the locked index as `not read`, the empty file and the missing column as an index that needs `beadloom reindex`; red first with the three fixtures; the Gate's doctor leg measured the same way; the doctor SPEC sentences #477 wrote restated; CHANGELOG line
    **Workaround:** `beadloom reindex` first; wait out the lock.
    **Bead:** `beadloom-pult` (filed by the coordinator on 2026-10-27 from `k2zt`'s F2; S5, dev; the S5 queue after the S4 merge; wave shape by `waves`)
    **measured_on:** 2026-10-27 9.0.0 (`c311f6ca`)

492. [2026-10-27] [LOW] `beadloom doctor` rewrites a rollback-journal index while reporting it clean

    **Severity:** low (a verb that checks the artifact writes to it — the class of #147, where `lint` did; no false word remains, because #477 restated the SPEC's `strictly read-only` sentence over what the CLI does)
    **Command:** `beadloom doctor` over a rollback-journal index, run by `beadloom-k2zt` (tech-writer, #477) on 2026-10-27 at `c311f6ca`: the file's sha256 `d896e63d…` → `82345c8c…`, `journal_mode` `delete` → `wal`, while doctor printed `11 check(s) clean` (`scratchpad/k2zt/m8-ro.txt`); a reindexed WAL index stayed byte-identical (`bd091e18` before and after)
    **Context:** doctor opens the index through `open_db` (`index_ops.py` line 171 at `c311f6ca`), which sets the journal mode, not through `open_db_readonly`. #147 (BDL-061 S2) made `lint --no-reindex` leave the file byte-identical; its residue, the `-wal`/`-shm` pair beside a WAL index, is `beadloom-tlzl` (S7).
    **Issue:** a read-only integration that trusts the verb gets a changed file and a clean verdict.
    **Expected:** doctor opens the index through the read-only opener and the file is byte-identical after a run under both journal modes, measured by sha256; the locked and missing index keep their verdicts; red first with a rollback-journal index; the other read-only verbs swept for the opener they use, as a table; the SPEC Constraints sentence restated as `read-only`; CHANGELOG line
    **Workaround:** copy the index before running doctor on a tree that must not change.
    **Bead:** `beadloom-n4fe` (filed by the coordinator on 2026-10-27 from `k2zt`'s F1; S5, dev; the S5 queue after the S4 merge; wave shape by `waves`)
    **measured_on:** 2026-10-27 9.0.0 (`c311f6ca`)

491. [2026-10-27] [MEDIUM] the project layer's README-pair paragraph says the flow documents are English set by `language: en` in a `flow.yml` that carries no `language:` key

    **Severity:** medium (a false word in the file an agent treats as authoritative: hand-written prose of this repository's project layer, composed into `.claude/CLAUDE.md`, names a setting its `flow.yml` does not hold — the sentence #489 removed from the rendered region; S4 under the owner's rule; rule first on the direction of the fix)
    **Command:** `git grep -n 'set by `language:'` at `2d718aa6`, run by `beadloom-byad` (dev, #489) on 2026-10-27: `.beadloom/flow/claude/CLAUDE.md:78` (`— PRD, RFC, CONTEXT, PLAN, ACTIVE, BRIEF are English, set by `language: en` in`), composed into `.claude/CLAUDE.md` line 524; the other hits are the tracker export and CHANGELOG; this repository's `.beadloom/flow.yml` has no `language:` key (measured by `beadloom-byad`, confirmed by the coordinator at `2d718aa6`)
    **Context:** #489 made the rendered `doc-language` region state the source of the language it renders (over this repository: `Beadloom's default: `.beadloom/flow.yml` sets no `language:` tag.`). The README-pair paragraph of the project layer (BDL-069) was written by hand while the region said `set by `language: en``, and restates that claim outside every auto-region, where `setup-rules --refresh` does not reach.
    **Issue:** one composed file now says in §3 that `flow.yml` sets no `language:` tag and in its project layer that the language is set by `language: en` in that file.
    **Expected:** rule first, the owner's word (question 17): (a) the project-layer sentence reworded to name the default and the key-less `flow.yml`, agreeing with the §3 sentence #489 renders; or (b) `language: en` written into this repository's `flow.yml`, after which both sentences read `set by `language: en`` and both are true; then the composed `.claude/CLAUDE.md` and every other adapter regenerated by the shipped command, quoted before and after, dated, with the `measured by` suffix, every other line byte-identical; `git grep` for the shape after: zero hits outside the tracker export and CHANGELOG; no CHANGELOG line (the project layer and `flow.yml` are this repository's own, never distributed)
    **Workaround:** read §3, not the project-layer paragraph, for where the language came from.
    **Bead:** `beadloom-dx3h` (filed by the coordinator on 2026-10-27 from `byad`'s F1; S4, rule first — owner question 17; dev; `d5i5` and `7bi4` depend on it; wave 1 by priority in `waves beadloom-k2zt beadloom-x1dl beadloom-k33s beadloom-v3os beadloom-y06r beadloom-dx3h` at `2d718aa6`, left unclaimed while blocked on the owner's word; the other five re-derived without it: the same order; question 17 ruled (a) by the owner on 2026-10-27: the project-layer sentence reworded, no key written; unblocked; CORRECTION 2026-10-28 by the coordinator from the `dx3h` dev agent's F2: the Command line's claim that the other hits are only the tracker export and CHANGELOG was false at `2d718aa6` — `git grep` there also hits `src/beadloom/onboarding/scanner/claude_md.py`, the agent-prime SPEC, the onboarding README, a feature file and a unit test, the renderer's true sentence for a `flow.yml` that sets a tag and its history; the coordinator's error in recording `byad`'s F1; the expected after-state is the two CLAUDE.md hits gone and those hits kept; wave 1 at `b6ef3ec0`, claimed 2026-10-28; the dev agent stopped before committing because the regeneration also rewrites `flow-manifest.json` with one foreign line (#515) — ruled option A by the coordinator: the three files committed as the shipped command produces them, the foreign line named in the commit body; landed `8abfe4d7` on 2026-10-28 by the dev agent alone on the tree, prose only: the sentence now reads `… are English, which is Beadloom's default: this repository's `.beadloom/flow.yml` sets no `language:` tag — and the two rules are about different files.` (the dev's wording, `tag` as in §3), `.claude/CLAUDE.md` and `.beadloom/flow-manifest.json` regenerated by `setup-agentic-flow` and `setup-rules --refresh`, three files +8 −8; the two CLAUDE.md hits gone, the renderer's hits kept; doctor byte-identical by `cmp`, `config-check` rc 0; no CHANGELOG line, `flow.yml` untouched, nothing attested; room 17 192 passed over 3 files, gate worktree 17 233 passed, 0 failed; closed)
    **measured_on:** 2026-10-27 9.0.0 (`2d718aa6`), 2026-10-28 (`8abfe4d7`)

490. [2026-10-27] [LOW] the Python STACK overlay states `uv`, `ruff (lint + format)` and `mypy --strict` as fixed text for every Python project, and this repository's composed `templates.md` now disagrees with its CLAUDE.md §0.1

    **Severity:** low, rule first (whether a prescription of the shipped flow counts as a statement about the project is the owner's call; if it does, S4: the overlay's `ruff (lint + format)` is false for this repository, where `ruff format --check` would reformat 540 files, and `.claude/CLAUDE.md` §0.1 reads `ruff (lint)` since `4ddb5944`)
    **Command:** `src/beadloom/onboarding/templates/commands/stack/python/templates.md.txt` lines 9–18 at `0b30d7f9`, composed into `.claude/commands/templates.md` lines 428–437: `- **Language:** Python 3.10+`, `- **Package manager:** uv`, `- **Framework:** pytest + pytest-cov`, `- **Linter:** ruff (lint + format)`, `- **Typing:** mypy --strict`; the review overlay says `mypy --strict` clean; `uv run ruff format --check src/ tests/` on this repository: `540 files would be reformatted, 1347 files already formatted` (measured by `beadloom-b0jl`, dev, #488, on 2026-10-27)
    **Context:** #136 (BDL-061 S3) moved these rows out of the core into `templates/commands/stack/<stack>/` so that the stack chooses them; inside a stack they are still fixed text, this repository's toolchain written for every Python project. #476 and #488 made the §0.1 lines of CLAUDE.md read the project's manifests and configuration, so one composed set now carries a read fact (`ruff (lint)`) and a prescribed one (`ruff (lint + format)`) for the same tool. 2026-10-27, the Explore role's axis (RFC Axes, `beadloom-w2dq`'s notes): the fact rows freeze at compose time in the commands and roles, which carry no auto-region, so the bead must give them a refresh path; the stack-neutral CORE composes Python tooling for every stack (`coordinator.md.txt` 66 and 411) — folded in under the same rule; `uv` has no reader.
    **Issue:** the overlay's rows are prescriptions of the flow written in the grammar of facts (`Framework:`, `Linter:`, `Typing:`); a Python project on pip, black and pyright is told its linter is ruff.
    **Expected:** rule first, the owner's word: (a) the rows are facts about the project, read through the same readers as §0.1 (declared tools, tool configuration) and dropped where the project declares nothing; or (b) they are the flow's prescriptions and say so in words, so the two sections of one composed set cannot disagree; then red first, the composed `templates.md` and the review overlay quoted before and after, dated, with the `measured by` suffix; the other stack overlays and the commands they compose swept for the same grammar, as a table; the agentic-flow-setup SPEC; CHANGELOG line.
    **Workaround:** a project fragment overriding the STACK section.
    **Bead:** `beadloom-w2dq` (filed by the coordinator on 2026-10-27 from `b0jl`'s F2; S5, rule first — owner question 16; rule (a) by the owner's ruling of 2026-10-27 (question 16): the rows are facts about the project, read through the same readers as §0.1 and dropped where the project declares nothing; re-ranked S4, P1, before `d5i5` pass 4; `d5i5` and `7bi4` depend on it; the `agentic-flow-setup` axis re-derived by the Explore role into the RFC before the dev bead runs; wave 1 by `waves` over the four remaining members at `cdb88665` after `v3os` closed, claimed and launched 2026-10-28; landed `bfb52924` on 2026-10-28 by the dev agent alone on the tree (36 files, +1384 −99: the facts live only in the carriers that refresh — the `stack-commands` auto-region of the composed core's Python overlay, rendered by `scanner/stack_commands.py` from `scanner/declared_tooling.py`, the one reader `_tool_lines` takes too, §0.1 byte-identical, re-rendered by `setup-rules --refresh` and read by `config-check` as `stale: stack-commands` (E3 measured: a fixture that came to declare pytest and ruff after composing drifted, refreshed and read `pytest / ruff check / # no type-check command… / beadloom ci`); uv read from a `uv.lock` or a `[tool.uv]` table, deciding only the `uv run ` prefix; the commands and roles carry no region and state no tool — templates.md's nine rows one pointer paragraph, the dev, test and review overlays pointers, the coordinator core stack-neutral, the JavaScript, TypeScript and Vue roles naming the project's `package.json` scripts as the source; five comment wordings name what Beadloom read and did not; eight fixtures composed before and after, every carrier × row in a table; this repository's composed files regenerated by `setup-agentic-flow` then `setup-rules --refresh` — the STACK region drops `(same check as CI)` and gains the rooms loop, `config-check` and `doctor` byte-identical by `cmp`; 216 new test cases red first — `102 failed, 155 passed` over HEAD's code — in two unit files, two features and a self-check; three existing tests adapted; the onboarding README, the flow-composer, agent-prime and agentic-flow-setup SPECs; CHANGELOG Fixed line; `docs audit` clean before the commit); green in a clean room over 36 files (17 595 passed, 191 skipped, 12 xfailed, 0 failed), the gate worktree at `bfb52924` `ci` rc 0 with `beadloom-w2dq owns no finding` and the `config-check` leg `[PASS]`, nine parts 17 636 passed, 150 skipped, 12 xfailed, 0 failed (self_check + release 489 s); closed 2026-10-28; twenty-four calls in CONTEXT; findings F1–F3 measured by the coordinator and filed as #525, F4 and F5 as #526 (rule first, owner question 23), F6 — `declared surface grew: 815 → 825` — is `7bi4`'s `--record-surface` step)
    **measured_on:** 2026-10-27 9.0.0 (`0b30d7f9`, `4ddb5944`), 2026-10-28 (`bfb52924`, the dev agent)

489. [2026-10-27] [MEDIUM] the CLAUDE.md doc-language region says the language is set by `language: en` in a `flow.yml` that carries no `language:` key

    **Severity:** medium (a false word in the file an agent treats as authoritative: the region names a setting in `.beadloom/flow.yml` that the file does not hold, and names the file over a project that has none; S4 under the owner's rule)
    **Command:** `_render_doc_language_section` over a `flow.yml` with no `language:` key, and over a project with no `flow.yml`, run by `beadloom-b0jl` (dev, #488) on 2026-10-27 at `0b30d7f9`: both return the sentence ending `MUST be written in English — set by `language: en` in `.beadloom/flow.yml`.`; this repository's `.beadloom/flow.yml` has no `language:` key and its `.claude/CLAUDE.md` §3 carries that sentence
    **Context:** #136 (BDL-061 S3) made `language:` a `flow.yml` field and the sentence the `doc-language` auto-region "rendered from `language:`". When the key is absent the region renders the default and names it as the project's setting. The class of #183, #487 and #488: a fact rendered that the project never stated.
    **Issue:** "set by `language: en` in `.beadloom/flow.yml`" names a key the file does not carry; over a project with no `flow.yml` it names a file that does not exist.
    **Expected:** the region states the source of the language it renders — the key when `flow.yml` sets one; the default, named as the default, when `flow.yml` has no key; the default and no file when there is no `flow.yml` — each sentence true and judged one by one, every change a named user-visible judgement call; red first with the measured `flow.yml`; a population table over `flow.yml` (absent / present without the key / `language: en` / another language) with the rendered sentence before and after; `setup-rules --refresh` over this repository quoted before and after, dated, with the `measured by` suffix; the other auto-regions swept for a rendered default named as a project setting, as a table with the source of each sentence; the agent-prime SPEC paragraph on the region; every other CLAUDE.md line byte-identical; CHANGELOG line.
    **Workaround:** write `language: en` into `.beadloom/flow.yml`, after which the sentence is true.
    **Bead:** `beadloom-byad` (filed by the coordinator on 2026-10-27 from `b0jl`'s F1; S4, dev, before `d5i5` pass 4; after `beadloom-b0jl`; `d5i5` and `7bi4` depend on it; wave 1 by `waves beadloom-k2zt beadloom-x1dl beadloom-k33s beadloom-v3os beadloom-y06r beadloom-byad` at `4ddb5944`, `shared_node: agent-prime` with `k33s`, `v3os` and `y06r`; claimed 2026-10-27; paused by the owner during GREEN and resumed by a second dev agent over the first one's uncommitted work; landed `2d718aa6` — the renderer reads `flow.yml` itself and renders four sentences, one per case (a valid tag, byte-identical to before; no file; a file with no tag, this repository's case; a file the loader refuses), 26 unit cases and 5 scenarios, an 18-row population with 14 changed, the other auto-region swept and clean, this repository's §3 now `Beadloom's default: `.beadloom/flow.yml` sets no `language:` tag.`, 16 913 passed in nine parts in the gate worktree; closed 2026-10-27; its F1, the same sentence in the hand-written project layer, is #491)
    **measured_on:** 2026-10-27 9.0.0 (`0b30d7f9`, `2d718aa6`)

488. [2026-10-27] [MEDIUM] the CLAUDE.md linter and type-checking lines carry Beadloom's own toolchain choices as the project's

    **Severity:** medium (a false word in the file an agent treats as authoritative: `mypy --strict` over a project whose `[tool.mypy]` says `strict = false`, `ruff (lint + format)` over a project that only lints; the class #183 closed for the version line; S4 under the owner's rule)
    **Command:** `_render_project_info_section(root)` over a `pyproject.toml` declaring `ruff` and `mypy` with a `[tool.mypy]` table holding `strict = false`, run by `beadloom-cjwe` (dev, #476) on 2026-10-27 at `227eab43`: it returns `'- **Linter/formatter:** ruff (lint + format)\n- **Type checking:** mypy --strict\n'`
    **Context:** #183 (BDL-061 S3b) found Beadloom's own version rendered as the adopter's and closed with five adopter fixtures; its Expected asked for a sweep of every rendered fact computed about Beadloom rather than about the project. The two qualifiers are this repository's toolchain (`.claude/CLAUDE.md` §0.1: `ruff (lint + format)`, `mypy --strict`), written for every project that declares the tool. #476 keeps the three line texts byte-identical by its judgement call 9 and names this as its F2.
    **Issue:** the line names the tool the project declares and then adds a claim the project never made.
    **Expected:** every qualifier in the project-info section is read from the project — `[tool.mypy] strict = true`, a ruff format configuration or a pre-commit hook, each judged and measured — or dropped, so the line names the declared tool and nothing the project did not say; a sweep of the whole rendered section for any remaining fact computed about Beadloom, as a table with the source of each line; red first with the measured `pyproject.toml`; the five adopter fixtures of `tests/adopter_project.py` rendered before and after, byte-identical where the fixture declares what the line says; doctor's rows over the same fixtures before and after; the agent-prime SPEC paragraph on the lines; CHANGELOG line.
    **Workaround:** read the project-info section CLAUDE.md got and correct it by hand.
    **Bead:** `beadloom-b0jl` (filed by the coordinator on 2026-10-27 from `cjwe`'s F2; S4, dev, before `d5i5` pass 4; after `beadloom-cjwe`; wave 1 by `waves beadloom-k2zt beadloom-x1dl beadloom-k33s beadloom-v3os beadloom-y06r beadloom-b0jl` at `227eab43`, `shared_node: doctor` with `k2zt`, `shared_node: agent-prime` with `k33s`, `v3os` and `y06r`; claimed 2026-10-27; landed `4ddb5944` — a new reader `tool_configuration.py` qualifies ruff by the lint and format modes it finds and mypy by the first configuration mypy itself would read, 145 unit cases and 4 scenarios, 266 population rows of which 168 changed; two premises measured false by the dev: doctor reads neither line, and this repository does not run `ruff format`; the fixture module is `tests/support/adopter_project.py`, not `tests/adopter_project.py`; this repository's line now reads `ruff (lint)`)
    **measured_on:** 2026-10-27 9.0.0 (`227eab43`, `0b30d7f9`)

487. [2026-10-27] [MEDIUM] the CLAUDE.md fallback sentence says Beadloom found no manifest over a manifest it read

    **Severity:** medium (a false word in the file an agent treats as authoritative: the project-info section says Beadloom found no pyproject.toml, package.json or Cargo.toml over a project whose `pyproject.toml` the renderer had just read; S4 under the owner's rule)
    **Command:** `_render_project_info_section(root)` over a `pyproject.toml` holding `[project]`, `name = "app"` and `dependencies = ["click"]`, with no `.beadloom/flow.yml`, run by `beadloom-cjwe` (dev, #476) on 2026-10-27 at `91843ae1` and at `227eab43` alike: it returns the one line `- _No project facts read: Beadloom found no pyproject.toml, package.json or Cargo.toml, and no .beadloom/flow.yml declaring a stack._` (the four file names in code spans in the rendered line)
    **Context:** the sentence is the renderer's fallback when the section has no other line. Until #476 a tool line decided by a substring (`- **Tests:** pytest` from a `pytest` anywhere in the manifest text) stood in the section on such a project and hid the fallback; #476 writes tool lines only for declared tools, so the fallback is reached and reads as it always did. `declared_dependency_names(root)` over the same project returns `('click',)`: the manifest was found and read. `k33s`'s F3 on 2026-10-27 at `177ef466`: a `package.json` that does not parse (a JSONC comment) reaches the same sentence through `setup-rules --refresh` — `found no … package.json` over a file that is present and unread; the unread case of the three sentences covers it, and the population table measures it.
    **Issue:** "found no" states a search that failed where the search succeeded and the reading yielded no stack fact. #183 named the rule for this file: unknown is not zero, and nothing is rendered rather than something false.
    **Expected:** three different sentences, each true and judged one by one — a manifest found and read that declares no stack fact; a manifest found that Beadloom could not read (#478's `unread_manifests`, named with its reason); no manifest at all — and a fourth case, `flow.yml` declaring a stack, judged with them; a project with a read manifest never says "found no"; red first with the measured `pyproject.toml`; a population table over manifest (absent / unread / read with no fact / read with a fact) × `flow.yml` (absent / declaring a stack); `setup-rules --refresh` and doctor output over each quoted before and after, dated, with the `measured by` suffix; the agent-prime SPEC paragraph on the fallback sentence; every other CLAUDE.md line byte-identical; CHANGELOG line.
    **Workaround:** read the project-info section CLAUDE.md got and correct it by hand.
    **Bead:** `beadloom-y06r` (filed by the coordinator on 2026-10-27 from `cjwe`'s F1; S4, dev, before `d5i5` pass 4; after `beadloom-cjwe`; wave 6 by `waves beadloom-k2zt beadloom-x1dl beadloom-k33s beadloom-v3os beadloom-y06r beadloom-b0jl` at `227eab43`, `shared_node: agent-prime` with `b0jl`, `k33s` and `v3os`; wave 1 by `waves` over the two remaining members at `58a45dd8` after `x1dl` closed, re-measured by the coordinator over `scratchpad/y06r-f/click2`, claimed and launched 2026-10-28; landed `8eb935bb` on 2026-10-28 by the dev agent alone on the tree (8 files, +591 −12: a new module `scanner/no_facts_sentence.py` (`render_no_facts_line`) assembles the sentence from the readers — `No project facts listed: Beadloom read `pyproject.toml`, which declares no test framework Beadloom knows, no ruff, no mypy and no version. The project has no `.beadloom/flow.yml` file to declare a stack.` over the measured pyproject; `No project facts read: Beadloom could not read `package.json` (<reason>). …` over an unread manifest; `found no` only over a project with no manifest at all, naming all seven the readers look for; `.beadloom/flow.yml` is not a valid flow configuration, so no stack was read from it.` over a refused `flow.yml`; a `flow.yml` the loader accepts always declares a stack, so that cell keeps its `- **Stack:** …` line; 35 tests, 31 red first — 15 unit sentence cases, 11 asserting a read manifest never says `found no`, 3 pinning the unchanged lines, 6 scenarios; the population table 10 manifest shapes × `flow.yml` (absent / declaring python / refused) = 30 cells, 16 fallback cells all changed and the 14 cells with a fact line byte-identical, counted by the coordinator from the agent's tables — the hand-off said 20 and 10; doctor byte-identical over all 30; this repository's `doctor`, `config-check`, `prime` and `setup-rules --refresh --dry-run` identical by `cmp`; the agent-prime SPEC paragraph, the onboarding README, CHANGELOG; `docs audit` 107 verified mentions); green in a clean room over 8 files (17 655 passed, 191 skipped, 12 xfailed, 0 failed), the gate worktree at `8eb935bb` `ci` rc 0 with `beadloom-y06r owns no finding`, nine parts 17 696 passed, 150 skipped, 12 xfailed, 0 failed (self_check + release 489 s); closed 2026-10-28; seventeen calls in CONTEXT, 1–10 user-visible; F1 → #528, the coordinator's reading of its table → #529)
    **measured_on:** 2026-10-27 9.0.0 (`91843ae1`, `227eab43`), 2026-10-28 (`58a45dd8` by the coordinator over `scratchpad/y06r-f/click2`; `3cb37481` before and `8eb935bb` after by the dev agent over 30 cells; `8eb935bb` by the coordinator over `click2`: `No project facts listed: Beadloom read `pyproject.toml`, …`)

486. [2026-10-27] [LOW] where `clean-room` builds the room without `--at` is stated nowhere, and it moved

    **Severity:** low (a documentation gap with a measured surprise: a 277 MB room with a `.venv` landed in TMPDIR, where no one looks for it)
    **Command:** `cd <scratch>/jdin/ && beadloom clean-room beadloom-jdin --project /Users/v.zoologov/beadloom --carry …`, run by `beadloom-jdin` (dev, #480) on 2026-10-27: the room was built at `/private/var/folders/ml/…/T/room-beadloom-jdin` (its `.beadloom-room.json` names the bead, the project and the commit `9823dd97`), not under the directory the command ran from
    **Context:** `beadloom-8xcv` and `beadloom-atvb`, launched with the same prompt text minus `--project`, reported their rooms under `<scratch>/<bead>/room-beadloom-<bead>`. `docs/services/cli.md` (the `clean-room` reference, from line 2371 at `1dbb6666`) and the wave-plan SPEC (`room_for`, from line 548) state the room's NAME and nothing about its parent directory when `--at` is not given; the coordinator's launch prompts assumed the working directory.
    **Issue:** a reader cannot know where a room lands, and the answer differs between two invocations that differ in `--project`.
    **Expected:** the rule for the room's parent directory without `--at` stated in the reference and the SPEC, measured, with the effect of `--project` on it; the command's own output naming the absolute path it built (judged whether it already does); if the location depends on `--project`, one rule made or the dependence named as the rule.
    **Workaround:** pass `--at <dir>`.
    **Bead:** `beadloom-o9te` (filed by the coordinator on 2026-10-27 from `jdin`'s F5; S5; the S5 queue after the S4 merge)
    **measured_on:** 2026-10-27 9.0.0 (`9823dd97`'s tree)

485. [2026-10-27] [LOW] `mypy --python-version 3.14` reports `importlib.abc` has no attribute `Traversable` in two site modules

    **Severity:** low (CPython 3.14 is not a declared room, so no CI leg sees it; the floor is 3.10 and `importlib.resources.abc.Traversable` exists since 3.9)
    **Command:** `uv run mypy --python-version 3.14 src/` at `1dbb6666`, run by `beadloom-jdin` (dev, #480) on 2026-10-27: 2 errors, `Module "importlib.abc" has no attribute "Traversable"`, in `src/beadloom/application/site/scaffold.py:62` and `src/beadloom/application/site/pages_workflow.py:56`
    **Context:** `importlib.abc.Traversable` was deprecated in 3.12 and removed in 3.14. The 33 declared rooms stop at 3.13.
    **Issue:** the day 3.14 becomes a room, or an adopter runs the site commands on 3.14, both imports fail.
    **Expected:** both imports from `importlib.resources.abc`; mypy clean for 3.10 through 3.14, measured; whether 3.14 becomes a declared room judged and put to the owner with its cost.
    **Workaround:** none needed below 3.14.
    **Bead:** `beadloom-ujhc` (filed by the coordinator on 2026-10-27 from `jdin`'s F4; S5, dev; the S5 queue after the S4 merge)
    **measured_on:** 2026-10-27 9.0.0 (`1dbb6666`)

484. [2026-10-27] [MEDIUM] the go.mod reader takes the lines of an `exclude (` or `replace (` block as requirements

    **Severity:** medium (a false word — CLAUDE.md names an excluded module among the dependencies — and a false verdict — a claim naming it reads OK; the owner's rule)
    **Command:** `declared_dependency_names(root)` (`src/beadloom/onboarding/scanner/project_facts.py`, `_GO_REQUIRE_RE`) over a go.mod that requires `real`, excludes `excluded` and replaces `old`, measured by `beadloom-jdin` (dev, #480) outside its bead on 2026-10-27 at `1dbb6666`: `('excluded', 'old', 'real')`
    **Context:** the pattern matches the module lines inside an `exclude (` block and a `replace (` block as it matches those of a `require (` block. An excluded module is one the project refuses; a replaced one is a redirection.
    **Issue:** doctor's test-framework sub-check reads `[ok] Test framework claim is declared by this project: excluded` for a claim naming it, and `setup-rules --refresh` writes the names into the CLAUDE.md project-info line.
    **Expected:** only `require` lines and the lines of a `require (` block declare; `exclude`, `replace`, `retract` and `tool` lines and blocks do not, and a `replace old => new` line judged; red first with the measured go.mod; the go.mod directive population (single-line and block forms, with and without `// indirect`) judged in a table; doctor's row and the CLAUDE.md project-info line quoted before and after, dated; the agent-prime SPEC where it describes the go.mod reader; CHANGELOG Fixed line.
    **Workaround:** none.
    **Bead:** `beadloom-fn16` (filed by the coordinator on 2026-10-27 from `jdin`'s F3; S4, dev, before `d5i5` pass 4; wave 1 by `waves beadloom-k2zt beadloom-x1dl beadloom-k33s beadloom-v3os beadloom-fn16` at `1dbb6666`, `shared_node: doctor` with `k2zt`, `shared_node: agent-prime` with `k33s` and `v3os`; landed `cb78e04f` on 2026-10-27, +426 −7 over 8 files, 41 unit cases and 3 scenarios: the row now reads `[warn] Test framework claim names nothing this project declares: excluded (declared: real)`)
    **measured_on:** 2026-10-27 9.0.0 (`1dbb6666`)

483. [2026-10-27] [LOW] `manifest_project_name` raises on a manifest that is not UTF-8

    **Severity:** low (a crash with a traceback, not a false word; the rule gives S5)
    **Command:** `manifest_project_name(root)` (`src/beadloom/onboarding/scanner/project_facts.py`) over a `pyproject.toml` holding the bytes `b'caf\xe9'`, measured by `beadloom-jdin` (dev, #480) outside its bead on 2026-10-27 at `1dbb6666`: `UnicodeDecodeError`
    **Context:** only the package.json branch of the function catches the error. #478 (`beadloom-atvb`) gave the dependency readers one walk that names a manifest that is `not UTF-8 text` as unread; the name reader did not follow.
    **Issue:** `init` and `setup-rules` crash where the dependency readers name the file.
    **Expected:** the name reader goes through #478's walk, returns `None` (or the next readable manifest's name) for a manifest it cannot decode and never raises; red first for each manifest it reads; the callers judged for what they print when no name is readable; the agent-prime SPEC where it describes the name reader; CHANGELOG Fixed line.
    **Workaround:** keep manifests UTF-8.
    **Bead:** `beadloom-tiqr` (filed by the coordinator on 2026-10-27 from `jdin`'s F2; S5, dev; the S5 queue after the S4 merge)
    **measured_on:** 2026-10-27 9.0.0 (`1dbb6666`)

482. [2026-10-27] [MEDIUM] `manifest_project_name` takes the first `name =` line of any table as the project name

    **Severity:** medium (a false word: the name reaches the CLAUDE.md heading on a first composition and `beadloom init`'s project name; the owner's rule)
    **Command:** `manifest_project_name(root)` (`src/beadloom/onboarding/scanner/project_facts.py`) over a `pyproject.toml` with `[tool.custom]` / `name = "not-the-project"` before `[project]` / `name = "real"`, and over a `Cargo.toml` with `[[bin]]` / `name = "tool"` before `[package]` / `name = "real"`, measured by `beadloom-jdin` (dev, #480) outside its bead on 2026-10-27 at `1dbb6666`: `('not-the-project', 'pyproject.toml')` and `('tool', 'Cargo.toml')`
    **Context:** the function matches the first `name =` line in the file, in whatever table it sits. #480 made a header reader that ends a table at the next header or array of tables; the name reader does not use it.
    **Issue:** a project whose first `name =` belongs to a tool table or a binary is named after it.
    **Expected:** the name read from the project table only (`[project]`, `[tool.poetry]` where Poetry declares it, `[package]`, go.mod's `module` line) through #480's header reader; red first with the two measured manifests; every manifest the function reads judged for the same class in a population table; the CLAUDE.md heading and init's name quoted before and after, dated; the agent-prime SPEC where it describes the name reader; CHANGELOG Fixed line.
    **Workaround:** keep `[project]` / `[package]` first in the manifest.
    **Bead:** `beadloom-v3os` (filed by the coordinator on 2026-10-27 from `jdin`'s F1; S4, dev, before `d5i5` pass 4; wave 4 by `waves beadloom-k2zt beadloom-x1dl beadloom-k33s beadloom-v3os beadloom-fn16` at `1dbb6666`, `shared_node: agent-prime` with `fn16` and `k33s`, `dependency_edge: doctor -> agent-prime` with `k2zt`; wave 1 by `waves` over the five remaining members at `34792412` after `uhbd` closed, claimed and launched 2026-10-28; landed `cdb88665` on 2026-10-28 by the dev agent alone on the tree (7 files: the name read from the project table only through #480's header reader, imported privately from `project_facts` — `[project]` first and `[tool.poetry]` only where `[project]` declares none, whatever the file order; `[package]` for Cargo; go.mod and package.json unchanged and pinned; a project table with no name gives no name and the next manifest or the directory is used, today's fallback; the TOML file decoded as `utf-8-sig`; 33 tests (29 unit, 4 scenarios) red first — `19 failed, 14 passed` on HEAD's code; 33 manifests in a population table, 15 changed, each with the reader's answer, the heading of a first composition by `setup-agentic-flow`, `init --bootstrap`'s root and `prime`'s first line; this repository's doctor, prime, `setup-rules --refresh --dry-run` and `config-check` byte-identical by `cmp`); green in a clean room over 7 files (17 377 passed, 191 skipped, 12 xfailed, 0 failed), the gate worktree at `cdb88665` `ci` rc 0 with `beadloom-v3os owns no finding` and nine parts 17 418 passed, 150 skipped, 12 xfailed, 0 failed; closed 2026-10-28; ten calls in CONTEXT; findings F1 filed as #524, F2 appended to #523)
    **measured_on:** 2026-10-27 9.0.0 (`1dbb6666`), 2026-10-28 (`cdb88665`, the dev agent)

481. [2026-10-27] [LOW] a Gradle or POM block comment that never closes is read as text, and the names inside it count as declared

    **Severity:** low (a false verdict — a `**Tests:** junit-jupiter` claim reads OK from a name inside the unclosed comment — but only over a file Gradle and Maven themselves refuse; filed S5 pending the owner's rank)
    **Command:** `declared_dependency_names(root)` (`src/beadloom/onboarding/scanner/project_facts.py`) over a `build.gradle` whose `/*` never closes and over a `pom.xml` whose `<!--` never closes, measured by `beadloom-atvb` (dev, #478) with its population script on 2026-10-26, `83790382` with its change applied (landed `6edafb7f`): `('guava', 'junit-jupiter')` and `('junit', 'testng')`
    **Context:** `scanner/manifest_comments.py` (#475) removes a block comment only when it closes; an unclosed one is left as text and its names are read. The Groovy and XML lexers run an unclosed comment to the end of the file; Gradle refuses the script and Maven the POM.
    **Issue:** a name that sits inside a comment is declared by nothing, and a claim naming it reads OK.
    **Expected:** an unclosed block comment runs to the end of the file, so no name inside it is declared — or the manifest is named unread with the reason through #478's `unread_manifests`; the Gemfile `=begin` block that never closes judged the same way (today the names before the block are read); red first with the two measured manifests; the agent-prime SPEC where it describes the comment removal; CHANGELOG Fixed line.
    **Workaround:** close the comment.
    **Bead:** `beadloom-t6bi` (filed by the coordinator on 2026-10-27 from `atvb`'s F2; S5 confirmed by the owner on 2026-10-27 (question 11) with the rule for the whole class: a manifest its own tool refuses — an unclosed Gradle or POM comment, an unclosed TOML array (#480 call 6), an unclosed go.mod block (#484 call 5), a Gemfile `=begin` that never closes — is named unread with the reason through #478's `unread_manifests`, and nothing in it is declared; the #480 and #484 shapes fold in here; dev; the S5 queue after the S4 merge)
    **measured_on:** 2026-10-26 9.0.0 (`83790382` with `6edafb7f`'s change applied), 2026-10-28 (`4aefb72c`, an instance of the class ruling 11 named: `packages = { find = { where = "lib" } }`, a string where setuptools wants an array — setuptools 84.2.1 refuses the manifest (`ValueError: invalid pyproject.toml config: `tool.setuptools.packages`.`) while `beadloom doctor` reads `[ok] Version claim matches: 1.0.0`; found by the `ycv8` dev agent (#501) as F1 over `scratchpad/ycv8/probe/where-string`, re-run by the coordinator over `scratchpad/ycv8-f/where-string-c`; the version read from a refused manifest folds into this entry's rule)

480. [2026-10-27] [MEDIUM] a TOML table header with leading whitespace is not found, so a valid manifest reads as declaring no dependency

    **Severity:** medium (a false word — `(declared: no dependency)` over a valid manifest that declares names — and a false verdict — a claim the indented group declares reads WARN; the owner's rule)
    **Command:** `declared_dependency_names(root)` (`src/beadloom/onboarding/scanner/project_facts.py`) over a `Cargo.toml` whose table header is written `  [dev-dependencies]` and over a `pyproject.toml` whose group header is written `  [project.optional-dependencies]`, measured by `beadloom-atvb` (dev, #478) with its population script on 2026-10-26, `83790382` with its change applied (landed `6edafb7f`): `()` for both
    **Context:** TOML ignores whitespace before a table header and before a key, so the manifest is valid and declares the names. `_toml_tables` (the header match at line start, #475) does not find the indented header; the names are not read.
    **Issue:** doctor's test-framework row says `(declared: no dependency)`; a `**Tests:** pytest` claim declared in the indented group reads `[warn] Test framework claim names nothing this project declares: pytest (declared: no dependency)`; `setup-rules --refresh` leaves the names out of the CLAUDE.md project-info line.
    **Expected:** the table reader accepts leading whitespace before a header and before a key as TOML does; red first with the two measured manifests; every line-anchored reader judged for the same class in a population table (the Poetry key reader, go.mod's require lines, Gemfile's gem lines, Gradle, POM — which accept indentation, measured) and fixed where the format allows it; doctor's row and the CLAUDE.md project-info line quoted before and after, dated; the agent-prime SPEC and the doctor SPEC where they describe the reader; CHANGELOG Fixed line.
    **Workaround:** write table headers at column one.
    **Bead:** `beadloom-jdin` (filed by the coordinator on 2026-10-27 from `atvb`'s F3; S4, dev, before `d5i5` pass 4; wave 1 by `waves beadloom-k2zt beadloom-x1dl beadloom-k33s beadloom-jdin` at `6edafb7f`; landed `1dbb6666` on 2026-10-27, +621 −25 over 10 files, 28 unit tests and 3 scenarios: the row now reads `[ok] Test framework claim is declared by this project: pytest`)
    **measured_on:** 2026-10-26 9.0.0 (`83790382` with `6edafb7f`'s change applied)

479. [2026-10-27] [MEDIUM] the version check reads a manifest that does not parse as a project that declares no version

    **Severity:** medium (a false word in a doctor INFO row — `this project declares none` over a manifest that declares the version and does not parse; the owner's rule)
    **Command:** `beadloom doctor --project <fixture>` over the monorepo fixture plus a root `package.json` whose first line inside the object is `// the web client` and which declares version `1.0.0`, with `**Current version:** 1.0.0` in CLAUDE.md, measured by `beadloom-atvb` (dev, #478) outside its bead on 2026-10-26, `83790382` with its change applied (landed `6edafb7f`): `[info] CLAUDE.md claims version 1.0.0; this project declares none in pyproject.toml, package.json or Cargo.toml — not verified.`
    **Context:** `_package_json_version` (`src/beadloom/onboarding/scanner/project_facts.py`) returns `None` when the JSON does not parse, the answer for a manifest that declares no version, and `detect_project_version` carries no not-read result. #478 gave the dependency reader `unread_manifests(root)` and doctor's dependency row the shape `Beadloom could not read package.json (<reason>) — not verified`; the version reader did not follow.
    **Issue:** the verdict (INFO, not verified) is honest; the sentence that the project declares none is false — the same class as #478 in the version reader.
    **Expected:** the version reader tells a present-but-unreadable manifest apart from one that declares no version, through #478's walk and reasons or a not-read result of its own; doctor's version row names the file and the reason the way the dependency row does, and keeps the old INFO row byte-identical for a project whose manifests parse and declare no version; red first with the commented `package.json`; the three version manifests judged for parse failures in a population table (not UTF-8, empty file, not an object, BOM), before and after; the CLAUDE.md `**Current version:**` line judged the same way; the doctor SPEC item 1 and the agent-prime SPEC where they describe the version reader; CHANGELOG Fixed line.
    **Workaround:** keep comments out of `package.json`.
    **Bead:** `beadloom-k33s` (filed by the coordinator on 2026-10-27 from `atvb`'s F1; S4, dev, before `d5i5` pass 4; wave 3 by `waves beadloom-k2zt beadloom-x1dl beadloom-k33s beadloom-jdin` at `6edafb7f`, `shared_node: agent-prime` with `jdin`, `shared_node: doctor` with `k2zt`; wave 1 of the four at `77b97d1d`, claimed 2026-10-27; landed `177ef466` — one version walk in the reading order pyproject.toml → package.json → Cargo.toml, a manifest not read named by the new public `unread_version_manifests(root)`, doctor's row `CLAUDE.md claims version <claim>; Beadloom could not read <file> (<reason>) — not verified.`, the old row byte-identical when every file present was read; a population of 46 rows, 20 changed; three pairs attested after the last code edit; 16 963 passed in nine parts in the gate worktree; closed 2026-10-27; thirteen judgement calls in CONTEXT; its F1 is #495, F2 #496, F3 a shape of #487)
    **measured_on:** 2026-10-26 9.0.0 (`83790382` with `6edafb7f`'s change applied), 2026-10-27 (`177ef466`)

478. [2026-10-26] [MEDIUM] a dependency manifest Beadloom cannot parse reads as one that declares no dependency

    **Severity:** medium (a false word in a doctor WARN row — `(declared: no dependency)` over a project whose manifest exists and names dependencies; the owner's rule)
    **Command:** `declared_dependency_names(root)` (`src/beadloom/onboarding/scanner/project_facts.py`) over a `package.json` that holds a JSONC comment, measured by `beadloom-8xcv` (dev, #475) outside its bead on 2026-10-26 with its change applied on `676f8c9f` (landed `26929dd4`): `()`; `beadloom doctor` then reads `[warn] Test framework claim names nothing this project declares: <claim> (declared: no dependency)`
    **Context:** since #473 the reader returns `None` when no manifest exists, and doctor renders that as the INFO row `Test framework claim '<claim>'; this project has no dependency manifest Beadloom can read — not verified.` (the doctor SPEC, line 272 at `26929dd4`). JSON has no comments, so the file does not parse; the reader returns the empty declaration `()` for it, and doctor renders the WARN row written for a project that declares none. #475's population table holds the case as "out of class: JSON has no comments".
    **Issue:** the row states that the project declares no dependency; the project declares them in a file Beadloom could not read. A parse failure reported as an empty declaration is a different class from #475 (a comment read as a name), and the SPEC's own INFO sentence — "no dependency manifest Beadloom can read" — names exactly this case while the code does not route it there.
    **Expected:** a manifest that is present and unreadable is told apart from one that declares nothing: the reader returns `None` (or a named not-read result) for a parse failure, and doctor renders the INFO `not verified` row naming the file; red first with the JSONC `package.json`; every manifest reader judged for the same class in a population table (which parse failures each can have and what it returns, measured); `detect_declared_dependencies` and the CLAUDE.md project-info line judged the same way, quoted before and after, dated; the doctor SPEC and the agent-prime SPEC where they describe the reader; CHANGELOG Fixed line.
    **Workaround:** keep comments out of `package.json`.
    **Bead:** `beadloom-atvb` (filed by the coordinator on 2026-10-26 from `8xcv`'s F2; S4, dev, before `d5i5` pass 4; wave 1 by `waves beadloom-k2zt beadloom-x1dl beadloom-atvb` at `26929dd4`, `shared_node: doctor` with `k2zt`; landed `6edafb7f` on 2026-10-26, +610 −25 over 11 files, 34 tests added: the row now reads `[info] Test framework claim 'jest'; Beadloom could not read package.json (not JSON: Expecting property name enclosed in double quotes at line 2, column 3) — not verified.`)
    **measured_on:** 2026-10-26 9.0.0 (`676f8c9f` with `26929dd4`'s change applied)

477. [2026-10-26] [MEDIUM] three sentences of the doctor SPEC's Invariants and Constraints state behaviour the code does not have

    **Severity:** medium (false words in a SPEC, the owner's rule)
    **Command:** `docs/domains/application/features/doctor/SPEC.md` lines 461, 463, 464 and 477 at `7ebcfa5f`, read by `beadloom-28xs` (tech-writer, #474) outside its bead against `run_checks`, with three measurements: `run_checks` over an index another connection held under `BEGIN EXCLUSIVE` (the `tests/support/locked_index` shape) printed `raised: OperationalError database is locked` and `checks entered: ['_check_empty_summaries']`; `_check_agent_instructions` with no issues returned five OK rows over `gw8l`'s fixture; `beadloom doctor` over an empty directory printed `Error: database not found. Run `beadloom reindex` first.` with rc 1
    **Context:** the Invariants section was reworded by `anic` (#470) for the check counts and by `28xs` for one scenario; the sentences about execution order, result shape and the pre-reindex run were never measured. Line ~470 of the same document already says a locked index raises out of the first check.
    **Issue:** `The connection checks (1 to 10) always execute. There is no mechanism to skip an individual check.` and `A failure in one check does not affect others.` — the first check raised and none of the others ran; `When a check finds no issues, it returns exactly one Check with Severity.OK` — the agent-instructions check returns one OK row per claim (version, CLI, MCP, stack, framework); `Running doctor before beadloom reindex will produce misleading results (e.g., all checks return OK on empty tables)` — the CLI refuses before any check runs (the OK-on-empty-tables half is true: `11 check(s) clean` over an empty file-held schema).
    **Expected:** each sentence states what the code does at the commit measured, dated, with the command and row quoted; the Invariants and Constraints sections judged sentence by sentence in a population table (sentence, what the code does, kept/changed), so the fix is a measurement over the two sections and not three spot repairs.
    **Workaround:** read `run_checks`.
    **Bead:** `beadloom-k2zt` (filed by the coordinator on 2026-10-26 from `28xs`'s F1–F3; S4, tech-writer, before `d5i5` pass 4; wave 2 after `8xcv` by `waves beadloom-x1dl beadloom-8xcv beadloom-k2zt` at `7ebcfa5f`, `shared_node: doctor`; wave 1 of the five at `2d718aa6`, claimed 2026-10-27; landed `77b97d1d` — the two sections judged sentence by sentence, 35 sentences, 9 changed, 3 reworded, 23 byte-identical (I7 exactly-N rows, I9 all-SELECT, I11 the read list, I19 the CLI half of `3x0f`'s line and C4 `strictly read-only` measured false beside the bead's four), every measurement dated `c311f6ca`; no pair attested (none stale); 16 913 passed in nine parts in the gate worktree; closed 2026-10-27; its F1–F3 are #492–#494)
    **measured_on:** 2026-10-26 9.0.0 (`7ebcfa5f`), 2026-10-27 (`c311f6ca`)

476. [2026-10-26] [MEDIUM] the CLAUDE.md renderer decides what tool lines to write by a substring of the whole manifest text

    **Severity:** medium (low at filing, a weakness of the same shape as #473 on the renderer side with no false line measured; re-ranked S4 under the owner's rule on 2026-10-27 when `fn16` (#484) measured one at `cb78e04f`: over a go.mod whose only `pytest` is the excluded module `example.com/pytest-shim`, beside `require example.com/real v1.0.0`, `_render_project_info_section(root)` returned `'- **Stack:** TypeScript\n- **Tests:** pytest\n'` while `declared_dependency_names(root)` returned `('real',)` — a false word in CLAUDE.md)
    **Command:** `src/beadloom/onboarding/scanner/claude_md.py` lines ~187–192, read by `beadloom-geso` (dev, #473) outside its bead at `d22c1517`
    **Context:** #473 replaced doctor's substring match with `doctor._names_in` over `declared_dependency_names` — a declared name as a whole word in the claim. The renderer that writes the project-info section of CLAUDE.md kept the old shape.
    **Issue:** whether CLAUDE.md says `Tests: pytest`, names ruff or names mypy is decided by `"pytest" in dep_lower` over the manifest text joined and lowercased — a substring of the whole file. A `pytest` inside a comment, a URL or another package's name writes a tool line the project never declared, and doctor then reads that line as a claim.
    **Expected:** the renderer reads the names the project declares through the one reader doctor uses (after #475), whole names; the three `gw8l` fixtures write byte-identical CLAUDE.md lines where the manifest declares the tool; red first with a manifest whose only `pytest` is in a comment; the agent-prime SPEC paragraph on the renderer.
    **Workaround:** read the project-info section CLAUDE.md got and correct it by hand.
    **Bead:** `beadloom-cjwe` (filed by the coordinator on 2026-10-26 from `geso`'s F2; S5, dev, after `beadloom-8xcv`, the S5 queue after the S4 merge; re-ranked S4 on 2026-10-27 after `fn16`'s F1, before `d5i5` pass 4; wave 1 by `waves beadloom-k2zt beadloom-x1dl beadloom-k33s beadloom-v3os beadloom-cjwe` at `cb78e04f`, `shared_node: doctor` with `k2zt`, `shared_node: agent-prime` with `k33s` and `v3os`; claimed 2026-10-27; landed `227eab43` on 2026-10-27, +598 −41 over 10 files, 105 unit cases and 3 scenarios: over the measured go.mod the section now reads `- **Stack:** TypeScript` alone and doctor closes `14 check(s) clean`)
    **measured_on:** 2026-10-26 9.0.0 (`d22c1517`); the false line 2026-10-27 9.0.0 (`cb78e04f`)

475. [2026-10-26] [MEDIUM] a quoted string inside a TOML comment in a dependency array is read as a declared dependency by both readers of pyproject

    **Severity:** medium (a false verdict — doctor reads OK for a test-framework claim naming a word from a comment — and a false word, the phantom dependency `beadloom-xx30` measured in CLAUDE.md; the owner's rule)
    **Command:** `declared_dependency_names(root)` (`src/beadloom/onboarding/scanner/project_facts.py`, new in #473) over a pyproject whose array reads `dependencies = [\n  "click",  # replaces 'nose'\n]`, measured by `beadloom-geso` (dev, #473) after its close on `d22c1517`'s tree: `('click', 'nose')`
    **Context:** `_array_strings` collects every quoted string of the array and does not skip a `#` comment. `detect_declared_dependencies` in the same module reads the array with `re.findall` of quoted strings, comments included — `beadloom-xx30` (BDL-076, open since 2026-10-02) measured `('click', 's', 'rich')` from the comment `# VitePress's own parser and markdown-it's port`, and `setup-rules --refresh` wrote `click, rich, s, ...` into CLAUDE.md.
    **Issue:** a `**Tests:** nose` claim over that manifest reads `[ok] Test framework claim is declared by this project: nose` (the row shape #473 landed), because the comment's `'nose'` is among the names the reader returns; on the renderer side the comment's `s` is a dependency CLAUDE.md names.
    **Expected:** one reader of the pyproject arrays, parsed with `tomllib` (`tomli` on 3.10) or with comments stripped before any quoted string is collected, used by both functions; red first with the two measured manifests asserting the comment contributes no name; the other six manifests judged for the same class in a population table; doctor's row and the CLAUDE.md project-info line quoted before and after, dated; `beadloom-xx30` closed in the same hand-off with its case as a test.
    **Workaround:** keep quoted strings out of comments inside dependency arrays (what `ujzb.21` did).
    **Bead:** `beadloom-8xcv` (filed by the coordinator on 2026-10-26 from `geso`'s F1; S4, dev, before `d5i5` pass 4; wave 2 after `28xs` by `waves beadloom-28xs beadloom-x1dl beadloom-8xcv` at `d22c1517`; closes `beadloom-xx30`; landed `26929dd4` on 2026-10-26, +605 −39 over 10 files, 25 tests added, `xx30` closed with it)
    **measured_on:** 2026-10-26 9.0.0 (`d22c1517`)

474. [2026-10-26] [MEDIUM] two documents state a severity the code no longer returns

    **Severity:** medium (false words in the CLI reference and the doctor SPEC, the owner's rule)
    **Command:** `docs/services/cli.md` line 9 and the doctor SPEC's testing scenario `Symbol drift graceful degradation: Verify that missing symbols_hash column returns OK with skip message` (line 494 at `cb408541`), read against `src/beadloom/application/doctor.py` by `beadloom-gw8l` (tech-writer, #472) outside its bead at `401bb164`; `beadloom doctor` over its three fixtures read `[ok] CLI has 45 commands registered.`
    **Context:** `beadloom-mgux` made a check that read no table answer `NOT_RUN` rows and be named not run in the closing line; the CLI sub-check returns `INFO` when no CLI group is registered. Neither document moved.
    **Issue:** `cli.md` 9 says the CLI sub-check `reports the registered names at OK severity unconditionally`; the SPEC scenario says a missing `symbols_hash` column `returns OK with skip message`. The code returns `INFO` in the first case and `NOT_RUN` in the second.
    **Expected:** both sentences state the severity the code returns at the commit measured, dated; the INFO condition stated where `cli.md` describes the leg; the scenario restated over `NOT_RUN` with the closing-line clause quoted, measured over an index without the column; every other `unconditionally` / `always OK` / `skip message` sentence in the two documents judged in a population table.
    **Workaround:** read the code.
    **Bead:** `beadloom-28xs` (filed by the coordinator on 2026-10-26 from `gw8l`'s F2 and F3; S4, tech-writer, before `d5i5` pass 4; wave 3 after `geso` and `x1dl` by `waves`; re-derived at `d22c1517` after `geso` closed: wave 1 of `waves beadloom-28xs beadloom-x1dl beadloom-8xcv`, claimed 2026-10-26; landed `7ebcfa5f` 2026-10-26 and closed)
    **measured_on:** 2026-10-26 9.0.0 (`401bb164`)

473. [2026-10-26] [MEDIUM] doctor's stack and test-framework sub-checks read OK for a claim the project does not declare

    **Severity:** medium (a false verdict: an `[ok]` row and a clean closing line over a wrong claim; the owner's rule)
    **Command:** `beadloom doctor` over `scratchpad/gw8l/fx/substr` (the monorepo fixture with instruction files) at `401bb164`, by `beadloom-gw8l` (tech-writer, #472) outside its bead
    **Context:** #183 moved the four project claims from keyword matching to the project's declarations; the match itself tokenises the claim into words of three or more characters and tests each as a substring of the manifest text or the declared stack.
    **Issue:** CLAUDE.md `**Tests:** jest for this project` with a pyproject that declares only pytest reads `[ok] Test framework claim is declared by this project: jest for this project`, because `project` occurs in `[project]`; `**Stack:** Rust, not python` reads `[ok] Stack claim covers the declared stack: python.`; the closing line `Doctor: 14 check(s) clean; measured by beadloom 9.0.0 from /Users/v.zoologov/beadloom/src/beadloom`.
    **Expected:** a claim is matched by the declared fact appearing as a whole word in the claim — the project declares pytest, so the claim must name pytest; `jest` is not `pytest` and `project` is not a framework — never by a word of the claim found somewhere in the manifest; the OK row names the declared fact it found, the WARNING row names what the claim said and what the project declares; red first with the two fixtures above and the `ok` fixture unchanged; the SPEC's sub-check paragraphs re-measured and re-quoted. The negation case (`Rust, not python` names python) is not this class — a check reads names, not grammar — and the SPEC says so in one sentence (a judgement call for the owner).
    **Workaround:** none; read the claim yourself.
    **Bead:** `beadloom-geso` (filed by the coordinator on 2026-10-26 from `gw8l`'s F1; S4, dev, before `d5i5` pass 4; wave 1 before `x1dl` by `waves`; landed `d22c1517` 2026-10-26 and closed)
    **measured_on:** 2026-10-26 9.0.0 (`401bb164`)

472. [2026-10-26] [MEDIUM] the doctor SPEC describes the agent-instructions sub-checks as they were before #183

    **Severity:** medium (false words in a SPEC, the owner's rule; the class is what the check compares, not how many checks there are — #466 and #470 held the counts in the same document)
    **Command:** `docs/domains/application/features/doctor/SPEC.md` lines 191, 195, 196, 199–200 and 340 (as numbered before `9df6f33e`), read by `beadloom-anic` (tech-writer, #470) outside its bead at `266f552e` against the code it names; filed by the coordinator from the hand-off
    **Context:** #183 moved the agent-instructions check from keyword matching to the project's own declarations; the SPEC's paragraphs under that check still describe the keywords.
    **Issue:** line 191 says the version claim is compared against `beadloom.__version__` — the code compares against the project's declared version and can return INFO; line 195 names the stack keywords `python` and `sqlite` — the code checks the declared stack; line 196 says "mentions `pytest`" — the code checks the framework against the project's manifests; lines 199–200 list OK and WARNING as the severities — INFO rows exist; line 340 carries the same `beadloom.__version__` dependency.
    **Expected:** every sentence under the agent-instructions check describes what the code does at the commit measured; the severities each sub-check can return listed in full with the condition for each; every claim measured by `beadloom doctor` over a fixture whose instruction file carries a wrong version, a wrong stack and a wrong framework, the rows quoted with their `measured by` suffix; docs only.
    **Workaround:** read the code.
    **Bead:** `beadloom-gw8l` (filed by the coordinator on 2026-10-26 from `anic`'s hand-off F1; S4, tech-writer, before `d5i5` pass 4; wave 1 before `x1dl` by `waves`)
    **measured_on:** 2026-10-26 9.0.0 (`266f552e`)

471. [2026-10-26] [LOW] one full verification run leaves 7–10 GB of virtual environments under its pytest basetemp, nothing reclaims them, and the `voo5` gate run died on a full disk

    **Severity:** low (no verdict is false; a run that dies on ENOSPC prints disk errors as test failures, and the hand-off written while the disk was full was lost — the agent's and the session's journals both end before it)
    **Command:** `du -sh /private/tmp/claude-501/*-bt*` and `du -sh /private/tmp/claude-501/btyv-bt/*` on 2026-10-26 after the `voo5` tech-writer's gate-worktree acceptance run ended `12 failed, 187 passed, 950 errors`, every one an ENOSPC; `df -h /` read `131Mi` free
    **Context:** every S4 bead ran its suites with `--basetemp=/private/tmp/claude-501/<bead>-bt` (#432), the clean room with its own `.venv` under the session scratchpad, and the gate worktree with another; 44 basetemps, 47 rooms and a 30G uv cache sat on the disk when it filled.
    **Issue:** `btyv-bt` 9.9G, `dgaq-bt` 8.3G, `i72n-bt` 7.6G, `f4ij-bt` 7.5G, `m0eg-bt` 7.3G — more than 40 GB over the S4 beads. Inside one: `room-13` 314M, `room-4` 335M, `gate2-4` 336M, `gate-4` 337M and their siblings, each a virtual environment the suite builds, about thirty per full run; an ordinary test directory (`test_without_since_the_change_current/proj`) is 416K. No command of the tool or the flow removes what a closed bead left; the coordinator's `rm` over `/private/tmp/claude-501/*` was refused by the permission classifier, so the owner removes them by hand.
    **Expected:** (1) the tests that build a room or a gate environment share one built environment per session or reuse the uv cache by hardlink, and the run states what it built and where, so a full run costs megabytes; (2) `beadloom clean-room` (or a sibling) lists and removes the rooms and basetemps a closed bead left, by bead id, refusing a directory it did not create; (3) the coordinator skill's launch order names a pre-flight — free space measured before a gate worktree is created, the threshold stated; (4) a role agent posts its COMPLETED comment with the judgement calls BEFORE the gate-worktree suites, so a dead run cannot take the hand-off with it. Measure first: which tests write `room-N` and `gate-N`, how many per run, how many bytes.
    **Workaround:** `rm -rf /private/tmp/claude-501/*-bt*` and the closed beads' rooms by hand; `uv cache prune` at the owner's discretion.
    **Bead:** `beadloom-w251` (filed by the coordinator on 2026-10-26; S5, after the S4 merge)
    **Ruling:** the owner (2026-10-26) re-ranked the bead right after `ze7s` and extended it: `clean-room --remove` and `beadloom reclaim <bead>` remove what a bead's runs created, so the flow's agents call a tool command instead of an `rm` the session's classifier refuses.
    **measured_on:** 2026-10-26 9.0.0 (`1e3ca6df`)

470. [2026-10-26] [MEDIUM] the doctor SPEC counts its checks as seven plus an eighth, ten, and seven or eight, against its own list of twelve

    **Severity:** medium (a false number in a SPEC, the owner's rule; the class of #466, the lines #466 did not name)
    **Command:** `docs/domains/application/features/doctor/SPEC.md` read by the coordinator at `1e3ca6df`; found by `beadloom-voo5` (tech-writer, #466) outside its bead; `beadloom doctor` over the monorepo fixture closes on `11 check(s) clean; 1 check(s) partly run (index_separator)`, measured at `ee8407e8` by `voo5`
    **Context:** `voo5` moved the quoted closing lines from `10 check(s)` to `11 check(s)`; the prose that counts the checks in words sits in other sections of the same SPEC and was not in its bead.
    **Issue:** line 39 `The first seven checks are private functions that accept a sqlite3.Connection … The eighth check (_check_agent_instructions)`; line 229 `run_checks executes the ten database checks in a fixed order, then conditionally runs the agent instructions check`; line 321 `The ten database checks always execute`; line 354 `produces seven Severity.OK results (or eight when project_root is provided …)`. The SPEC's own headings list twelve checks, `#### 1.` through `#### 12.` — ten over the connection and two over the project root (`git_root`, `agent_instructions`); this entry first said eleven and one, the coordinator's miscount, corrected 2026-10-26 from `anic`'s measurement of `doctor.py` 1043–1055.
    **Expected:** every count in the SPEC's prose matches the list beside it or names the commit it was measured at and the count since; a number that adds nothing rephrased as "the connection checks"; the all-clear acceptance line restated over the measured count; CHANGELOG Fixed line if alone on the tree.
    **Workaround:** read the headings, not the prose.
    **Bead:** `beadloom-anic` (filed by the coordinator on 2026-10-26 from `voo5`'s hand-off; S4, tech-writer, after `voo5`, before `d5i5` pass 4)
    **measured_on:** 2026-10-26 9.0.0 (`1e3ca6df`)

469. [2026-10-26] [LOW] bd 1.0.4 `bd update ""` applies the change to the most recently updated bead, while `bd show ""` refuses the same id as ambiguous

    **Severity:** low (nothing beadloom prints is false and bd's echo names the bead it touched; the damage is silent to a script that does not read the echo)
    **Command:** `bd update "$M1" --notes …` three times and `bd update "$M2" --status in_progress --assignee v.zoologov:tech-writer:$M2` with both variables empty after a failed `bd create --graph` (title over 500 bytes); `bd show ""`; on this repository's tracker at `6b62889c`, bd 1.0.4
    **Context:** the coordinator's own mistake while filing the pass-3 findings: the create failed, the id variables stayed empty, and the next five commands ran with `""` as the id.
    **Issue:** each `bd update ""` printed `✓ Updated issue: <id>` and exited 0 for a bead the command was never given — the most recently updated one: `beadloom-d5i5`'s notes were REPLACED three times (restored from the HEAD export, byte-equal), then `beadloom-nlop` was moved to `in_progress` with the assignee `v.zoologov:tech-writer:` (reverted). `bd show ""` on the same tracker prints `Error fetching : ambiguous ID "" matches 1512 issues` and exits non-zero. Two commands, one argument, two resolutions.
    **Expected:** (1) the coordinator skill's landing order says that every id passed to bd comes from a checked non-empty variable and that the echo's id is compared with the one intended; (2) `bd_seam.run_bd`, the project's one bd call site, refuses an empty positional id before calling bd, in words, held by a test; (3) the measurement reported upstream to steveyegge/beads, the link kept here.
    **Workaround:** guard every id variable (`[ -n "$id" ]`) and read the echo.
    **Bead:** `beadloom-doqm` (filed by the coordinator on 2026-10-26 from its own mistake; S5)
    **measured_on:** 2026-10-26 9.0.0 (`6b62889c`; bd 1.0.4)

468. [2026-10-26] [LOW] `waves` holds a plan bead behind a running bead that is blocked BY it — an order no landing can satisfy

    **Severity:** low pending the owner's rank (the row states the tracker's data truly; the order derived from it cannot be carried out; the trigger was a tracker state the coordinator has stopped producing)
    **Command:** `beadloom waves beadloom-voo5` at `6b62889c` with `beadloom-d5i5` in progress and depending on `beadloom-voo5`
    **Context:** `d5i5` is the standing S4 review bead; between passes it stayed `in_progress` from its pass-1 claim while pass 3 had just filed `voo5` as a fix it depends on. The #453 rule: running work holds wave 1, a plan bead that conflicts with it waits.
    **Issue:** the plan printed `2 wave(s) for 1 bead(s), 0 serialisation(s), 1 against 1 running bead(s)`, `Wave 1: no bead of this plan`, `Wave 2: beadloom-voo5` and the row `beadloom-d5i5 | beadloom-voo5 — blocked_by_bead: beadloom-voo5` — the plan bead waits for a running bead that cannot close until the plan bead lands. After `bd update beadloom-d5i5 --status open` the same plan printed `1 wave(s) … 0 against 0 running bead(s)`, `Wave 1: beadloom-voo5`.
    **Expected:** when the running bead is the DEPENDENT of the plan bead, the plan bead takes wave 1 and the row names the anomaly (`running while blocked by a bead of this plan`) as a finding the coordinator can act on; the other serialisation kinds unchanged; red first over `tests/support/work_item_census.py` with one in-progress bead that depends on the plan's bead.
    **Workaround:** keep a review bead `open` between passes; it is no bead's running work then.
    **Bead:** `beadloom-v57i` (filed by the coordinator on 2026-10-26; S5 confirmed by the owner on 2026-10-27 (question 9); after `btyv`)
    **measured_on:** 2026-10-26 9.0.0 (`6b62889c`; bd 1.0.4)

467. [2026-10-26] [LOW] the shipped action writes stderr into the report the PR comment posts

    **Severity:** low (the exit code is right under pipefail; a warning or traceback on stderr becomes part of a PR comment)
    **Command:** `ci-templates/action.yml` line 38: `beadloom sync-check --report 2>&1 | tee "$report" || code=$?`, read by the coordinator; found by `d5i5` pass 3 (Nitpick 7) at `6b62889c`
    **Context:** #426 (`7sdl`) made the step record its exit code on every exit and post the report on every run; the redirection merges the two streams into the file the comment step posts.
    **Issue:** anything beadloom writes to stderr — a deprecation, a traceback, the hook's own words — lands in the pull request's comment body beside the report table.
    **Expected:** stdout alone into the report file, stderr to the job log (visible in the run, not in the comment), the exit code recorded as today; the GitLab template checked for the same shape; the ci-setup guide states what the comment carries. Measured locally with a stub binary writing to both streams; not run on a GitHub runner, whose workflows do not use the action.
    **Workaround:** none needed until stderr speaks.
    **Bead:** `beadloom-jleh` (filed by the coordinator on 2026-10-26 from `d5i5` pass 3 Nitpick 7; S5; after `7sdl`)
    **measured_on:** 2026-10-26 9.0.0 (`6b62889c`)

466. [2026-10-26] [MEDIUM] the CLI reference, the doctor SPEC and the current release notes quote doctor's closing line as `10 check(s)` after the eleventh check was added

    **Severity:** medium (a false number in reference documents and in the `[Unreleased]` CHANGELOG, the owner's rule)
    **Command:** `sed -n '447p;461p' docs/services/cli.md`; `awk 'NR==1111||NR==1118' CHANGELOG.md` with the heading above them `## [Unreleased]`; the doctor SPEC around lines 133–134 (per the review); `beadloom doctor` over the review's fixture — found by `d5i5` pass 3 (Minor 2) at `6b62889c`, the lines read by the coordinator
    **Context:** `3x0f` (#449) added the docs-inside-docs-dir check and moved the acceptance feature to `11 check(s) clean; 1 check(s) partly run (index_separator)`; the prose that quotes the closing line did not move.
    **Issue:** `docs/services/cli.md:447` reads `Doctor: 10 check(s) clean; 1 check(s) partly run (index_separator); …` and `:461` `Doctor: 10 check(s): 0 error(s), 1 warning(s), 0 info; …`; the doctor SPEC quotes `10 check(s)` twice; `CHANGELOG.md:1111` and `:1118`, under `[Unreleased]`, quote `10 check(s)`. Measured by the review: `Doctor: 11 check(s): 0 error(s), 1 warning(s), 0 info; 1 check(s) partly run (index_separator)`.
    **Expected:** every quoted doctor closing line reads as measured at HEAD, with the command that produced it; where a CHANGELOG entry records a past measurement, the entry says so and names the count it has become; docs and CHANGELOG only, no code.
    **Workaround:** run `beadloom doctor` and read the count.
    **Bead:** `beadloom-voo5` (filed by the coordinator on 2026-10-26 from `d5i5` pass 3 Minor 2; S4, tech-writer; `d5i5` pass 4 and `7bi4` depend on it)
    **measured_on:** 2026-10-26 9.0.0 (`6b62889c`)

465. [2026-10-26] [MEDIUM] the `sync-check --report` note counts a `[not verified]` row as judged, and the SPEC states 'judged' two ways on one page

    **Severity:** medium (a false word: a row the check itself calls 'not checked' is counted among the rows it judged; the owner's rule)
    **Command:** `beadloom sync-check --report --project scratchpad/d5i5-p3/fx/every` and `… --ref unsure` at `6b62889c`; found by `d5i5` pass 3 (Major 1), reproduced by the coordinator
    **Context:** `tek4` (#450) and `b4ql` (#461) made the note and the sentences count from one `ClosingSentence`, with 'judged' meaning every row read that is not `exempt` (b4ql call U2: stale, missing and incomplete rows count as judged). The sync-check SPEC says, around line 651, that by the owner's ruling 'judged' is said of the `ok` rows only, and four lines later that stale, missing and the other verdicts the check reached count as judged.
    **Issue:** the whole-project report prints `the other verdicts count the 8 row(s) the check read: 7 judged, 1 exempt by declaration.` while its table holds `[not verified] unsure: unsure.md <-> src/unsure/unsure.py (not checked: no baseline — the index was rebuilt and git could not supply one)`; `--report --ref unsure` prints `the other verdicts count the 1 row(s) the check judged.` over that single not-checked row, exit 0. One page says 'judged' and 'not checked' of the same row.
    **Expected:** RULE FIRST — the owner says what 'judged' covers: (a) every row the check reached a verdict on (ok, stale, missing, incomplete, doc_changed), with `unverified` named apart as not verified and `exempt` apart, so the note reads e.g. `the 8 row(s) the check read: 6 judged, 1 not verified, 1 exempt by declaration`; or (b) the `ok` rows only, which moves the b4ql count and the closing sentences too. Then one count from the `ClosingSentence`, the note and the sentences in one vocabulary, the SPEC stating the rule once; red first over the fixture and its `--ref unsure` narrowing; `sync-update`, `--json`, `--porcelain` and the exit codes unchanged.
    **Workaround:** read the table, not the note.
    **Ruling:** the owner chose (a) on 2026-10-26 — every row the check reached a verdict on is judged; unverified and exempt rows are named apart.
    **Bead:** `beadloom-x1dl` (filed by the coordinator on 2026-10-26 from `d5i5` pass 3 Major 1; S4 by the owner's rule; rule (a) ruled on 2026-10-26; after `b4ql`; `d5i5` pass 4 and `7bi4` depend on it; on 2026-10-27 the owner ruled question 6: #461's no-exempt note takes variant B (`the other verdicts count the N row(s) the check read`), folded into this bead so one vocabulary — read is the population, judged is the rows with a verdict — lands in one change, three no-exempt goldens and the #420 scenario step with it; wave 1 by `waves` over the three remaining members at `bfb52924` after `w2dq` closed, claimed and launched 2026-10-28; landed `58a45dd8` on 2026-10-28 by the dev agent alone on the tree (16 files, +450 −70: the note reads `the other verdicts count the N row(s) the check read` and, where unverified or exempt rows exist, `: M judged, K not verified, L exempt by declaration` with the absent parts left out and the judged part kept at `0 judged`; the closing sentences byte-identical — a population whose only rows are unverified gets none, as before; the SPEC states the rule once in the paragraph "What 'judged' covers (BDL-UX #465)" with the dated rulings; four goldens, b4ql's feature and unit rows and the #420 step moved by the named line only; `--json`, `--porcelain`, stdout, stderr and exit codes byte-identical by `cmp` over 129 before/after files, each `--report` differing by the note line alone; 25 tests, 20 red first (`20 failed, 5 passed`); the cli-commands DOC, `cli.md` and CHANGELOG; `docs audit` 107 verified mentions); green in a clean room over 16 files (17 620 passed, 191 skipped, 12 xfailed, 0 failed), the gate worktree at `58a45dd8` `ci` rc 0 with `beadloom-x1dl owns no finding`, nine parts 17 661 passed, 150 skipped, 12 xfailed, 0 failed (self_check + release 478 s); closed 2026-10-28; nine calls in CONTEXT; F1 → #527, F2 → entry 436)
    **measured_on:** 2026-10-26 9.0.0 (`6b62889c`), 2026-10-28 (`bfb52924` by the coordinator; `58a45dd8`, the dev agent and the coordinator over `scratchpad/d5i5-p3/fx/every`: `6 judged, 1 not verified, 1 exempt by declaration`, `--ref unsure` `0 judged, 1 not verified`, this repository `829 row(s) the check read`)

464. [2026-10-26] [LOW] `docs/**/*.md` carry code spans wrapped across two lines, and the rule against it lives only in launch prompts

    **Severity:** low (nothing a command prints is false; a formatting rule every agent is told and no check reads for)
    **Command:** an odd-backtick scan over the lines outside fences of `docs/**/*.md` (by `beadloom-btyv`, hand-off F5, at `7de551c8`); `sed -n '2159,2161p' docs/services/cli.md` and `sed -n '99,100p' docs/domains/application/features/wave-plan/SPEC.md` by the coordinator
    **Context:** the coordinator's launch prompts carry 'never wrap a code span across two lines in `docs/**/*.md`' as a hard rule for every agent since S4; no Gate leg, doctor check, lint rule or docs-audit step reads for it, and the prose written before the rule was never brought to it.
    **Issue:** `docs/services/cli.md` wraps `` `refs: billing, `` / `` shipping` `` around line 2160 and more at lines 55/56, 81/82, 134/135; the wave-plan SPEC wraps `` `refs: wave-plan; `` / `` sync-check` `` at 99/100 and more at 606/607, 696/697, 776/777 — both confirmed by reading the lines. A rule that is told to every agent and checked by nobody is a rule whose violations are found only by the reader who happens to look.
    **Expected:** the owner's word first on where the check lives (a doctor check, a lint rule or a docs-audit leg) and on whether it blocks; then the check names each wrapped span by file and line and states the population it read (files and spans), and the existing spans are joined on one line by a docs-only step, measured before and after.
    **Workaround:** the scan above, by hand.
    **Bead:** `beadloom-nyrq` (filed by the coordinator on 2026-10-26 from the `btyv` hand-off F5; S5; the owner ruled on 2026-10-27 (question 8): a docs-audit leg of the Gate, blocking; the existing wrapped spans joined in the same bead)
    **measured_on:** 2026-10-26 9.0.0 (`7de551c8`)

463. [2026-10-26] [LOW] `tests/test_cli_waves.py` models an epic as a bead that depends on its children, a tracker shape bd never writes, so the fixture could not show the #458 defect

    **Severity:** low (a test fixture; nothing user-visible)
    **Command:** reported by `beadloom-btyv` (hand-off F4) at `7de551c8` — `_census_row("epic", depends_on=("a","b","c"))` in `tests/test_cli_waves.py`; `bd list --all --json` on this repository's tracker (1238 rows, bd 1.0.4). Not re-measured by the coordinator, who does not read tests.
    **Context:** on the live tracker every `parent-child` edge is accompanied by the child's `parent` field and no parent depends on its children — 0 of 65 parents. `btyv` found the same shape in the acceptance step `given_work_item_with_ready_beads` (the work item DEPENDED on its members); three scenarios went red on the #458 fix for that reason alone, and it fixed the step. `tests/test_cli_waves.py` was left as it was because its cases still pass — the children carry `parent`.
    **Issue:** a fixture whose shape the tracker never produces holds a case that cannot happen and is silent on the one that does: the candidate rule of #275/#458 was invisible to it.
    **Expected:** the census rows in `tests/test_cli_waves.py` model the shape bd writes (the `parent` field plus the `parent-child` edge from the child), built by or equal to `tests/support/work_item_census.py`'s tracker so one shape serves every `waves` test; a comment or self-check beside the fixture names the shape as bd 1.0.4's measured one.
    **Workaround:** none needed; the tests pass.
    **Bead:** `beadloom-k4tw` (filed by the coordinator on 2026-10-26 from the `btyv` hand-off F4; S5, tests only; after `btyv`)
    **measured_on:** 2026-10-26 9.0.0 (`7de551c8`; bd 1.0.4)

461. [2026-10-26] [MEDIUM] the `sync-check --report` note says the check judged the rows its closing sentence says it did not judge

    **Severity:** medium (one page, one word with two meanings: the note under the status table counts exempt rows as judged, the sentence two lines below says they were not; the owner ruled on 2026-10-25 that 'judged' is said of ok rows only)
    **Command:** `beadloom sync-check --report --project <fixture>` over a project of one ok and one exempt row (`scratchpad/tek4/fx-after/okex`, built by `beadloom-tek4` from the every-verdict support module)
    **Context:** found by `beadloom-tek4` (hand-off F1) after its change landed the judged-only sentence; reproduced by the coordinator at `f82c16e8`.
    **Issue:** the report prints `` `unchecked` counts the nodes that declare a document and contribute no pair; the other verdicts count the 2 row(s) the check judged. `` and, two lines below, `All judged documentation is up to date; 1 row(s) exempt by declaration, not judged.` The note's words are #442's (sync-check SPEC, the line under the table), written before the ruling; `tek4` left them because #440's Expected keeps the whole-project report byte-identical where the rule is not involved, and here it is involved.
    **Expected:** the note counts what the check read — `the other verdicts count the N row(s) the check read` — and, when exempt rows exist, names them apart (`… the N row(s) the check read: M judged, K exempt by declaration`), from the same closing-sentence object `tek4` built, so the note and the sentence share one vocabulary. Rule first on one point: whether the no-exempt note also moves its verb from 'judged' to 'read', or keeps its bytes.
    **Workaround:** read the sentence, not the note.
    **Bead:** `beadloom-b4ql` (filed by the coordinator on 2026-10-26 from the `tek4` hand-off F1; S4 by the owner's rule — a false word in the report; wave 1 before `btyv` by `waves` at `f82c16e8`, shared `cli`; the no-exempt verb: the owner chose variant B on 2026-10-27 (question 6), landing in `x1dl` (#465); landed `58a45dd8` 2026-10-28 with #465 — the no-exempt note reads `the other verdicts count the N row(s) the check read`, the three no-exempt goldens, this bead's feature and unit rows and the #420 step moved by the named line)
    **measured_on:** 2026-10-26 9.0.0 (`f82c16e8`), 2026-10-28 (`58a45dd8`)

462. [2026-10-26] [LOW] `clean-room --carry` with an absolute path crashes with a traceback instead of resolving or refusing it

    **Severity:** low (a traceback where a sentence belongs; the room directory is left empty and the file is untouched)
    **Command:** `beadloom clean-room beadloom-tek4 --at <dir> --no-environment --carry /Users/v.zoologov/beadloom/CHANGELOG.md`
    **Context:** found by `beadloom-tek4` (hand-off F2) on its first clean-room call; the traceback is in `scratchpad/tek4/abs-probe.log`, read by the coordinator, who did not re-run it so as not to record a room for a closed bead.
    **Issue:** exit 1 with `shutil.SameFileError: PosixPath('/Users/v.zoologov/beadloom/CHANGELOG.md') and PosixPath('/Users/v.zoologov/beadloom/CHANGELOG.md') are the same file` — the agent names the cause: the carry step joins the project root and the room path with the named path, and joining an absolute path ignores the base, so source and destination are the same file. The help (`--carry TEXT  A project file to copy into the room, repeatable`) names no form, and a path copied from a shell is absolute as often as not.
    **Expected:** an absolute path under the project root is resolved relative to it and copied; a path outside the root, or one that is no file, is refused by name with exit 1 and no traceback; the help names the form.
    **Workaround:** relative paths only.
    **Bead:** `beadloom-ukt3` (filed by the coordinator on 2026-10-26 from the `tek4` hand-off F2; S5)
    **measured_on:** 2026-10-26 9.0.0 (`f82c16e8`; the agent's run, its log read by the coordinator)

458. [2026-10-26] [MEDIUM] `waves` derives no work item for beads their parent holds by the tracker's parent-child edge, says so in a false sentence and leaves the running work uncompared; through the blocker step it derives a childless review bead as the work item

    **Severity:** medium (a false sentence about the tracker, and the comparison against running work that #453 made correct is skipped for every plan of this epic whose beads share no blocker; the first line does say `running work not compared`)
    **Command:** `beadloom waves gy2n flt2` (and `waves gy2n x5jx`, `waves tek4`, `waves tek4 gy2n`) at `cd553f2a` on this repository's tracker, bd 1.0.4
    **Context:** `beadloom-ba9w` holds 267 beads by `parent-child` dependency edges (`bd show beadloom-ba9w --json`: `dependents` 267, all `parent-child`; `bd show --json` and `bd list --all --json` carry a `parent` field beside every such edge and no `parent_id` key at all — the coordinator's first reading, 'every bead's `parent_id` is null', was false and is corrected here on 2026-10-26 from the `btyv` hand-off); `beadloom waves --parent beadloom-ba9w` reads that closure and answers `42 wave(s) for 47 bead(s), 938 serialisation(s), 47 against 1 running bead(s)`. Found by `beadloom-dgaq` (hand-off F2) in its fixture replay over the live tracker; re-measured by the coordinator.
    **Issue:** without `--parent`, each of the four plans prints `Ready under this plan's work item and not in it:` / `no work item in this census contains every bead the plan was asked about, so there is no one population to hold the list against` and `In progress under this plan's work item, and compared against it:` / `NOT COMPARED — no work item was derived for this plan, so no bead already in progress beside it could be found or compared`, first line `running work not compared` — while the parent of both beads holds them one edge away. When the asked beads share a blocker the derivation does find a work item through it: the replay of `waves 3x0f tek4` named `beadloom-d5i5`, a review bead with no child, as the work item (`every ready bead under beadloom-d5i5 is in this plan (1 of 26 bead(s) under beadloom-d5i5 are ready)`), so 'under' is said of a bead nothing is under, and the 26 are its blockers.
    **Expected:** the candidate work items are reached by the same parent-child edges `--parent` reads, so a plan of two beads of one epic derives that epic (or the narrowest slice holding both) and is compared against its running work; a bead with no parent-child closure of its own is never a work item, and the blocker step only extends a closure. The SPEC's rule in words — parent-child closure plus one step of blockers, narrowest first — is unchanged.
    **Cause (found by `beadloom-btyv`, fixed at `7de551c8`):** two defects, neither the one the entry guessed. (a) The four plans were typed with short ids; `_read_bead` in `services/commands/waves.py` kept the typed id although `bd show gy2n` answers `beadloom-gy2n`, so no candidate of the full-id census contained them — typed in full, `waves beadloom-gy2n beadloom-flt2` derived `beadloom-ba9w` at the same code. (b) `_populations` in `application/waves/population.py` made every census bead a candidate, and a childless bead's closure is its blockers alone, so the narrowest closure holding a one-bead plan was `d5i5`'s (28) or `7bi4`'s (29) over the epic's (275) — the class of #275 (`beadloom-jd2g`, closed 2026-10-26 as fixed here). After the fix a plan names each bead by the id bd answers with, a candidate is a bead the census names as some bead's parent, the blocker step only widens a candidate, and `--parent ba9w` derives what `--parent beadloom-ba9w` derives. A plan that changes can move its exit code either way: the false `focus-document` failure goes (1 → 0), the running work now compared can add `running_not_compared` (0 → 1).
    **Workaround:** pass `--parent <work-item>` on every plan.
    **Bead:** `beadloom-btyv` (filed by the coordinator on 2026-10-26 from the `dgaq` hand-off F2; S4 by the owner's rule — a false sentence in the plan; after `tek4`, which shares `cli`; landed `7de551c8` and `237caccb` 2026-10-26)
    **measured_on:** 2026-10-26 9.0.0 (`cd553f2a`; bd 1.0.4)

459. [2026-10-26] [LOW] `bd ready --limit 0`, which the core and the coordinator skill call authoritative for what is launchable, lists the merge-slot bead and the open work item itself as ready P0 beads

    **Severity:** low (two rows a reader must know to skip; nothing beadloom prints is false, and the rows are bd's)
    **Command:** `bd ready --limit 0` on this repository, bd 1.0.4
    **Context:** found by `beadloom-dgaq` (hand-off F3), re-run by the coordinator at `cd553f2a`: the first two rows read `○ beadloom-ba9w ● P0 Debt to zero: …` and `○ beadloom-merge-slot ● P0 Merge Slot`.
    **Issue:** `.claude/CLAUDE.md` §2 and §5 ('Only take from `bd ready`', 'Do NOT take P2/P3 while P0/P1 exist') and `/coordinator` step 3 ('`bd ready --limit 0` is authoritative for what is launchable') name the list as the population of work; the list holds the landing lock's bead, which is never work and is P0 for as long as the repository exists, and the open work item, whose children are the work. An agent following the words takes a P0 that cannot be done. #358 covered the slot bead in the Gate's ownership block; this is the tracker's own list.
    **Expected:** one sentence each in the core (`CLAUDE.md`'s bd section) and in the coordinator skill's template naming the two rows that are never work — the merge-slot bead, and an epic or slice that holds children — so every composed copy carries them; `beadloom waves --parent` already plans the children and never the parent, so the words follow what the plan does.
    **Workaround:** skip the two rows by hand.
    **Bead:** `beadloom-otgz` (filed by the coordinator on 2026-10-26 from the `dgaq` hand-off F3; S5, docs)
    **measured_on:** 2026-10-26 9.0.0 (`cd553f2a`; bd 1.0.4)

460. [2026-10-26] [LOW] the surface-drift row names the watched set and never the surface that moved, so the attestation it asks for cannot be read for

    **Severity:** low (an advisory row whose remedy — read the document, then `sync-update` — needs a fact the row withholds)
    **Command:** `beadloom sync-check` on the shared tree at `cd553f2a`; `beadloom sync-check --json`, the `references` array; `beadloom sync-update <doc>`
    **Context:** seven rows, `[warn] README.md (surface drift: watches=cli,graph,flow.yml; run \`beadloom sync-update README.md\`)` and the same for `README.ru.md`, `docs/architecture.md` (`watches=graph,cli`), the bdd-scenarios, parallel-waves and testing guides and `docs/services/cli.md` — the seven #401 named, cleared by `beadloom-0abo` at `a14e7a66` on 2026-10-24 and drifted again. Found by `beadloom-dgaq` (hand-off F1) at `272523a9`, before its own change. The coordinator found what moved by git history: one graph change since the clearing (`5c4c8f06`, the `ref-attestation` component node added under `application`), no change to the 94 usage lines of the CLI reference, none to `flow.yml`; none of the seven documents names the node or a node count, and they were re-baselined on 2026-10-26.
    **Issue:** the row says which surfaces the document watches and not which one moved; `--json` gives `{"status": "surface_drift", "watches": "cli,graph,flow.yml", "reason": "surface_drift", "severity": "warning"}` and no more; `sync-update <doc>` prints the same row. A reader who wants to re-baseline honestly — read the document against the change — has to reconstruct the change from the commit log, as the coordinator did here.
    **Expected:** the row and the JSON name the surface whose hash moved (`moved: graph`) beside the watched set, in `sync-check` and `sync-update` alike; a rule the owner gives before code on whether it also names what moved in it (the node ids added or removed, the command path), since each signature is one hash today.
    **Workaround:** `git log <last clearing>..HEAD -- .beadloom/_graph .beadloom/flow.yml` and the CLI reference's usage lines.
    **Bead:** `beadloom-5l72` (filed by the coordinator on 2026-10-26 from the `dgaq` hand-off F1; S5, rule first on the second half)
    **measured_on:** 2026-10-26 9.0.0 (`cd553f2a`)

457. [2026-10-25] [LOW] the Gate attributes to a bead a finding that holds on its commit's base too

    **Severity:** low (the line states its rule — `by the files its commits changed` — and nothing in it is false; what it leaves out is that the finding predates the commit)
    **Command:** `beadloom ci` in the gate worktree of `8d46c1de` (`scratchpad/3x0f/gate_ci.txt` line 16 and line 82)
    **Context:** `beadloom-3x0f`'s commit added two lines to `docs/domains/infrastructure/README.md`; that README has no `## Features` heading at `a14872c2` (the commit's base) and none at `8d46c1de`, measured by the coordinator with `git show <rev>:docs/domains/infrastructure/README.md`.
    **Issue:** the ownership report reads `owned by beadloom-3x0f: 1 finding(s), by the files its commits changed`, and the one finding is `missing_sections: infrastructure: the document is missing section(s) its peers carry — Features`, which the base carries unchanged. A reader of the verdict takes the bead to have introduced a finding it did not touch; the 928 unattributed findings beside it are the same kind of pre-existing debt, named differently only because no claimed commit touched their files.
    **Expected:** rule first, the owner's word before code: the ownership report compares a finding against the commits' base (`scope_base`, D-S1d) and names a finding that holds on the base too as `pre-existing on the base` apart from the bead's own, with both counts on the line (`owned by <bead>: 0 new finding(s), 1 pre-existing on <base> among the files its commits changed`); the JSON `claims` entry carries both numbers. The coordinator's recommendation is to adopt the rule.
    **Workaround:** read the finding's file against the base by hand.
    **Bead:** `beadloom-5hp4` — #400 (2026-10-24, `ky4s`: a pre-existing lint warning attributed to the bead that edited the node's SPEC) is the same class, found by the coordinator on 2026-10-26 while filing the `dgaq` hand-off; `beadloom-x5jx`, filed 2026-10-25, is closed as folded into it, and this entry keeps the measurement; S5, rule first
    **measured_on:** 2026-10-25 9.0.0 (the gate run's tee at `8d46c1de`; the heading's absence on both revisions by the coordinator)

456. [2026-10-25] [LOW] the debt report and the TUI rule panel do not show lint's built-in docs-directory finding

    **Severity:** low (no false claim measured: the two surfaces build their findings from `evaluate_all` and never held built-in findings; read from the code, not yet measured)
    **Command:** `beadloom debt` (the debt report) and the TUI's rule panel on a project whose graph declares a `docs:` entry outside the docs directory (the #449 fixture, `scratchpad/3x0f/fx/ref`)
    **Context:** `beadloom-3x0f` hand-off finding F2: `lint` reports the refusal as the built-in finding `docs-inside-docs-dir` (#449), and the two surfaces that call `evaluate_all` directly (BDL-070 A4 named them) do not pass through the place where `lint` adds it.
    **Issue:** a project `lint --strict` fails on reads clean in the debt report's Rule Violations and in the TUI's rule panel, if the reading of the code is right.
    **Expected:** the bead measures first, through both surfaces on the fixture; if confirmed, one place builds the finding list `lint`, the debt report and the TUI read (built-in findings included), and each surface's count says what it counted.
    **Workaround:** run `beadloom lint --strict`.
    **Bead:** `beadloom-flt2` (filed by the coordinator on 2026-10-25 from the `3x0f` hand-off F2; S5)
    **measured_on:** not yet measured (read from the code at `8d46c1de` by the `3x0f` agent); the bead measures first

455. [2026-10-25] [MEDIUM] `sync-check` counts declared documents it has no row for and names none of them

    **Severity:** medium (a number the reader cannot reconcile with the rows under it: 3 declared, 2 rows, no word on the third; the owner ruled on 2026-10-25 that a `docs:` entry is never dropped silently and the counts add up — `sync-check` is the surface the ruling did not name; the coordinator flags it for an S4 re-rank)
    **Command:** `beadloom sync-check`, `--json` and `--report` at `8d46c1de` over `scratchpad/3x0f/fx/ref` (node `added` declares `[../NOTES.md, README.md]`, `docs/README.md` absent) and over `scratchpad/3x0f/fx/txt` (node `added` declares `[x.txt]`, `docs/x.txt` on disk)
    **Context:** after `beadloom-3x0f` (#449) `reindex`, `doctor` and `lint` refuse `../NOTES.md` by name, and `doctor` names `docs/x.txt` as declared and not indexed. `sync-check` is unchanged by that bead on purpose (its `docsync.py` was `m0eg`'s file).
    **Issue:** on `fx/ref` the check prints `[missing] added: docs/README.md`, the closing line `2 row(s): 1 ok, 0 stale, 1 missing …`, and `--json` `summary.declared_docs: 3`, `unchecked: []`; nothing names `../NOTES.md`. On `fx/txt` the check prints one `[ok]` row, `1 row(s)` and `declared_docs: 2`; nothing names `docs/x.txt`, which is accepted, exists and is no document the index reads. In both the count exceeds the rows and the output does not say by what.
    **Expected:** the summary carries `refused_docs` (the entries `reindex` refused) beside `declared_docs`, and the human, `--json` and `--report` outputs name each declared entry the count holds and no row shows, with its reason (`refused: outside docs/`, `not a document type the index reads`), so `declared_docs` = rows + named entries on every run; one rule with #449's `refused_docs` table; exit codes unchanged.
    **Workaround:** run `beadloom doctor` beside `sync-check`; since #449 it names both kinds.
    **Bead:** `beadloom-gy2n` (filed by the coordinator on 2026-10-25 from the `3x0f` hand-off F1 and its unmeasured item, both measured by the coordinator; S4 by the owner's ruling of 2026-10-27 (question 1: a number the reader cannot reconcile with the rows is a false number); P1, before `d5i5` pass 4; `d5i5` and `7bi4` depend on it; wave shape by `waves`; wave 1 at `8abfe4d7`, claimed 2026-10-28; the code landed `f1e1db03` on 2026-10-28 by the dev agent alone on the tree (17 files: `summary.refused_docs` beside `declared_docs`, a top-level `declared_without_row` list, a `[warn] <ref>: <entry> (<why>)` line per named entry in the human output and a `### Declared documents no row shows` section in the report; three reasons — `refused: outside docs/`, `not a document type the index reads`, `on disk, not read by the last reindex`; the closing line's row count and the exit codes unchanged; the identity asserted over both fixtures and this repository; 5 scenarios, 14 tests, all red first; this repository's outputs byte-identical save the two new JSON lines); the clean room and the gate worktree NOT built — the disk-space STOP (#471) at 14 GiB, the suite run on the tree instead, 17 260 passed, 0 failed; the STOP lifted the same day after the owner freed 88 GB — the clean room 17 214 passed over 17 files (191 skipped, 48 of them `self_check` for the room carries no git), the gate worktree at `f1e1db03` `ci` rc 0 with `beadloom-gy2n owns no finding: 0 introduced, 1 present before this commit` and nine parts 17 255 passed, 150 skipped, 12 xfailed, 0 failed; VERIFIED; closed 2026-10-28; fifteen calls in CONTEXT; findings F2–F5 filed as #516–#519)
    **measured_on:** 2026-10-25 9.0.0 (`measured by beadloom 9.0.0 from /Users/v.zoologov/beadloom/src/beadloom` at `8d46c1de`, two fixtures), 2026-10-28 (`f1e1db03`, the dev agent)

454. [2026-10-25] [LOW] the MCP attestation result says nothing about the ref's own drifted reference document

    **Severity:** low (no false claim: the result makes no up-to-date statement; a row the CLI prints since #447 is absent from the MCP result)
    **Command:** the MCP `mark_synced` tool over a ref whose declared document carries a `watches` marker and has drifted (the #445 fixture)
    **Context:** `beadloom-m0eg` hand-off finding F2, read from the code by the agent; not yet measured through the MCP server.
    **Issue:** the result is built from the ref's pair rows and carries no reference row, so an MCP client attesting the ref sees no word about its drifted own document, while `sync-update <ref>` prints `[warn] <doc> (surface drift: …)` and withholds its sentence.
    **Expected:** the `mark_synced` result (and the per-ref MCP check result if one exists) carries the reference rows `CheckPopulation.references_of` picks for the ref, with status and reason — the same rows the CLI prints; measured first through the MCP server and the before result recorded verbatim; red first; MCP DOC.
    **Workaround:** run `beadloom sync-check --ref <ref>` beside the MCP call.
    **Bead:** `beadloom-3ypm` (filed by the coordinator on 2026-10-25 from the `m0eg` hand-off; S5)
    **measured_on:** not yet measured (read from the code at `f89629e9`); the bead measures first

453. [2026-10-25] [MEDIUM] `waves` said a bead could run beside a running one that it serialises when both are in the plan

    **Severity:** medium (a false planning verdict the coordinator acted on: two agents edited one working tree at once)
    **Command:** `beadloom waves beadloom-3x0f beadloom-tek4` at `2f99ca11` with `beadloom-m0eg` in progress; `beadloom waves beadloom-m0eg beadloom-3x0f` at `f89629e9`
    **Context:** the coordinator planning after the owner's rulings; `beadloom-m0eg`'s hand-off reported the serialisation and its gate covered its own commit only.
    **Issue:** the first plan said `2 wave(s) for 2 bead(s), 1 serialisation(s), 2 against 1 running bead(s)`, `Wave 1: beadloom-3x0f`, `Wave 2: beadloom-tek4`, with no finding against the running bead; `3x0f` was launched beside `m0eg` on it. The second plan, over the same pair as plan beads, says `1 serialisation(s)` with the row `beadloom-3x0f | beadloom-m0eg — shared_node: axes-section`. The two beads' notes also share the refs `sync-check` and `doc-sync`. The comparison against a running bead missed a shared node the in-plan comparison finds.
    **Expected:** one scope derivation and one comparison for every pair, in-plan or against a running bead; the `N against M running bead(s)` line is followed by the same `shared_node` rows when they exist; red first: two beads sharing a node, one in progress outside the plan, the serialisation reported; the two measured plans reproduced in a fixture; waves DOC/SPEC. The bead names whether the derivation or the comparison differed.
    **Workaround:** run `waves` over the running bead and the candidate together before launching beside it.
    **Bead:** `beadloom-dgaq` (filed by the coordinator on 2026-10-25; S4; `d5i5` pass 3 and `7bi4` depend on it; after `3x0f` and `tek4` in the shape `waves` gives)
    **measured_on:** 2026-10-25 9.0.0 (two `waves` runs by the coordinator at `2f99ca11` and `f89629e9`)

452. [2026-10-25] [LOW] after a `--only` commit the index keeps the ACTIVE.md the hook corrected, and nothing says so

    **Severity:** low (nothing false is printed; a `M ` entry the committer did not stage waits to revert the hook's reconciliation at the next plain commit)
    **Command:** `PATH=… git commit --only <six documents including ACTIVE.md> -F <msg>` (the coordinator's chore `4a957212`), then `git status --short` and `git diff --cached ACTIVE.md`
    **Context:** `beadloom-m0eg` hand-off finding F1 (ACTIVE.md `MM` after its own `--only` commit, attributed to the hook by timing), measured by the coordinator at `f89629e9`.
    **Issue:** the commit landed the hook's reconciliation (`git show 4a957212 -- ACTIVE.md`: `| beadloom-ea6c | … | ✓ done |`, `| beadloom-tek4 | … | blocked |`) where the coordinator had written `closed 2026-10-25` and `ready (wave 2, after m0eg)`; after the commit the real index still held the coordinator's words (`git diff --cached`: `-… ✓ done` / `+… closed 2026-10-25`, `-… blocked` / `+… ready (wave 2 …)`; saved as `scratchpad/coord-active-index-ghost.diff`), the working file equalled HEAD, `git status` showed `M ` and then `MM`. The hook printed no `withheld:` line and no word about the index. Cause: `git commit --only` runs the hook with `GIT_INDEX_FILE` at a temporary index; `active-sync --stage`'s `git add` lands there and is committed, and the real index keeps the entry staged before the hook ran. The coordinator's landing order has carried `git restore --staged ACTIVE.md` as the workaround since S3.
    **Expected:** `active-sync --stage` (or the hook around it) also writes the reconciled blob into the real index when `GIT_INDEX_FILE` names a temporary one, or prints one line naming the path whose index entry it left behind; the hook's paragraph says which; a test committing with `--only` through the installed hook over a scratch repository asserts no `M ` for ACTIVE.md afterwards, red first; the landing order drops the `restore --staged` step once this lands.
    **Workaround:** `git restore --staged <ACTIVE.md>` after every `--only` commit that stages it.
    **Bead:** `beadloom-nu03` (filed by the coordinator on 2026-10-25 from the `m0eg` hand-off; S5)
    **measured_on:** 2026-10-25 9.0.0 / git (tree at `f89629e9`; one commit and two inspections by the coordinator)

451. [2026-10-25] [LOW] `waves` does not know CHANGELOG.md as a medium every bead writes

    **Severity:** low (nothing false is printed; a shared file is compared by no medium, so two beads placed in parallel can commit each other's release-notes hunk)
    **Command:** `beadloom waves beadloom-3x0f beadloom-tek4` at `2f99ca11` with `beadloom-m0eg` running
    **Context:** the coordinator planning the wave after the owner's rulings of 2026-10-25.
    **Issue:** the plan placed `3x0f` in wave 1 beside the running bead and named its media: graph-files, working-tree, commit-gate, landing-order, focus-document, doc-baseline, tracker-ids. Every fix bead of this slice writes a `Fixed` line into `CHANGELOG.md`, which no node owns, so no scope compared it and no medium named it; the working-tree medium listed `CHANGELOG.md` among the 15 paths differing from HEAD as 'owned by no bead in this plan', although the hunk is the running bead's. In one working tree the second bead's `git commit --only CHANGELOG.md` commits the first's uncommitted hunk too — the focus-document class (#257): correct in the tree, wrong in the history.
    **Expected:** a `changelog` medium: the release-notes file(s) (`CHANGELOG.md` by default, configurable in `.beadloom/config.yml`) are a document every bead of a plan writes; the plan states it in the 'Shared by every wave' block with the rule (one line per bead, staged by path with the bead's own commit, never committed whole while a neighbour's hunk is in it, or the coordinator lands the lines), and the working-tree medium names a running bead's hunk as that bead's; red first over a plan of two beads; waves DOC/SPEC.
    **Workaround:** this wave: `3x0f` does not edit `CHANGELOG.md` and reports its line; the coordinator lands it in the chore.
    **Bead:** `beadloom-q2oh` (filed by the coordinator on 2026-10-25; S5)
    **measured_on:** 2026-10-25 9.0.0 (tree at `2f99ca11`; one `waves` run by the coordinator)

450. [2026-10-25] [MEDIUM] a report says 'up to date' of a row it did not check

    **Severity:** medium (a verdict the check did not reach: the row's own line says `not checked`, the closing sentence says up to date)
    **Command:** `beadloom sync-check --report --ref excused --project <git copy of the every-verdict fixture>` beside `beadloom sync-check --ref excused` and `beadloom sync-update excused </dev/null`
    **Context:** `beadloom-i72n` judgement call 3, put to the owner on 2026-10-25 and ruled; re-measured by the coordinator at `2f99ca11`.
    **Issue:** `sync-check --ref excused` prints `[exempt] excused: excused/ACTIVE.md <-> src/excused/excused.py (not checked: ACTIVE.md records progress within a bead, not what the code is; …)` and `1 row(s): 0 ok, … 1 exempt`; `--report --ref excused` counts `| ok | 0 |`, `| exempt | 1 |` and closes `All documentation of excused is up to date.`, rc 0. `sync-update excused` says it honestly: `Named and left: 1 row(s) an attestation cannot bring current: … (exempt) — exempt from freshness by declaration, so there is nothing to attest`, no 'up to date'. #419's Expected (ok or exempt earns the sentence) and #395's ruling (ok only) disagreed in one word; #440 (`ea6c`) asked for an explicit line over zero rows from the same object.
    **Expected:** the owner's ruling: 'up to date' is said only of what was judged — ok rows — and never of exempt rows; the report names what it did not judge; one rule across `sync-check` and `sync-update`. The closing sentence is one object: all judged rows ok and no exempt → unchanged; ok and exempt rows → `All judged documentation{of_clause} is up to date; N row(s) exempt by declaration, not judged.` (the bead fixes the words and records them); only exempt rows → no 'up to date', the explicit line; zero rows → `No pair read{of_clause}; nothing judged.` (#440's words, folded in); the whole-project sentence follows the same rule; exit codes, `--json`, `--porcelain`, plain output unchanged; SPEC #419 and #442 sections amended; CHANGELOG Fixed (#450, #440).
    **Workaround:** read the verdict table above the sentence; an `exempt` count beside `ok 0` means nothing was judged.
    **Bead:** `beadloom-tek4` (filed by the coordinator on 2026-10-25 on the owner's ruling; S4; `ea6c` / #440 folded in; `d5i5` pass 3 and `7bi4` depend on it)
    **measured_on:** 2026-10-25 9.0.0 (the S4 code at `2f99ca11`; four runs by the coordinator, `scratchpad/coord-q1-excused.txt`)

449. [2026-10-25] [MEDIUM] a declared document outside the docs directory vanishes without a word

    **Severity:** medium (ruled 2026-10-25: doctor's `no doc linked` is a false word of the graph and `declared_docs` a number the rows do not add up to; the silence is a defect of the ruled contract)
    **Command:** `beadloom sync-check --project <copy of the reference fixture>` after node `added` is given `docs: [../NOTES.md, README.md]` with both files at the project root, committed, reindexed; `sync-check --json`; `doctor`; `ctx added`
    **Context:** `beadloom-f4ij` hand-off finding F3 (read from `read_declared_docs`), measured by the coordinator at `e0ded298`.
    **Issue:** `sync-check` prints `[missing] added: docs/README.md (declared in the graph, not on disk)` and no row for `../NOTES.md`; `--json` says `declared_docs: 3` over two rows and `unchecked: []`; `doctor` says `[warn] Node 'added' has no doc linked.`; `ctx added` says the TO-BE space holds no document. The sync-check SPEC (about line 721) says a `sync_state` row names its document relative to the docs directory, so `README.md` → `docs/README.md` is the contract and that row is true; the `../NOTES.md` entry is dropped with no word, and the declared count does not add up to the rows.
    **Expected:** RULE FIRST, the owner decides: (1) a `docs:` entry may point outside the docs directory (a service's root `README.md` is a common case) — the pair is indexed and judged like any other; or (2) it may not — `reindex`, `doctor` and `lint` name the entry and the node with an error and never drop it silently. Either way `declared_docs` equals the rows plus the named refusals, and doctor says `no doc linked` only of a node that declares none; the `docs:` contract written into the architecture-model guide; red first over both spellings.
    **Workaround:** declare documents under the docs directory only; compare `declared_docs` with the row count by hand.
    **Ruling:** the owner, 2026-10-25: Beadloom is spec-driven and the documentation path is one clear place — `docs_dir` (default `docs/`, configurable in `.beadloom/config.yml`); a `docs:` entry resolving outside it is refused by name (entry and node) at `reindex`, `doctor` and `lint`, never dropped; `declared_docs` equals rows plus named refusals; doctor says `no doc linked` only of a node declaring none; `README.md` → `docs/README.md` stays the contract and the architecture-model guide states it.
    **Bead:** `beadloom-3x0f` (filed by the coordinator on 2026-10-25 from the `f4ij` hand-off; re-ranked S4 on the ruling; `d5i5` pass 3 and `7bi4` depend on it)
    **measured_on:** 2026-10-25 9.0.0 (the S4 code at `e0ded298`; one build and four runs by the coordinator, `scratchpad/coord-f3`)

448. [2026-10-25] [LOW] two feature files share one scenario name

    **Severity:** low (nothing is printed falsely; under pytest-bdd the two collapse into one test, #406)
    **Command:** `grep -rh '^\s*Scenario' tests/acceptance --include='*.feature' | sort | uniq -d`
    **Context:** `beadloom-f4ij` hand-off finding F1 (its uniqueness grep before naming its own scenarios), re-measured by the coordinator at `e0ded298`.
    **Issue:** exactly one duplicate across 991 Scenario lines: `a node reached through code edges only counts zero test edges and has no such heading`, in `tests/acceptance/context-oracle/why/a_test_edge_is_shown_apart_by_why.feature` line 25 and `tests/acceptance/services/tui/a_test_edge_is_shown_apart_by_the_tui.feature` line 44. #406 (`du14`) asks the scenario-binding self-check to name such a pair; this is the pair.
    **Expected:** one of the two renamed so the name says its surface, its step binding moved with it; the grep prints nothing; the collected-test count of the two modules before and after recorded on `du14` as #406's measured example.
    **Workaround:** none needed; the rename is the fix.
    **Bead:** `beadloom-z79o` (filed by the coordinator on 2026-10-25 from the `f4ij` hand-off; S5)
    **measured_on:** 2026-10-25 (tree at `e0ded298`; one grep by the coordinator)

447. [2026-10-25] [MEDIUM] `sync-update <ref>` says all docs are up to date while the ref's own reference document has drifted

    **Severity:** medium (a false user-visible verdict about the ref's own documentation; the row that would contradict it is not printed)
    **Command:** `beadloom sync-update steady --project <the #445 fixture: docs/steady.md with a watches=graph marker, baselined, the graph moved> </dev/null`; `beadloom sync-update steady --check --project <the same>`
    **Context:** `beadloom-f4ij` hand-off finding F2 (read from `_attest_interactively`), measured by the coordinator at `e0ded298` over the coord-f1 fixture.
    **Issue:** `sync-check --ref steady` prints `[ok] steady: steady.md <-> src/steady/steady.py` and `[warn] docs/steady.md (surface drift: watches=graph; run `beadloom sync-update docs/steady.md`)`. `sync-update steady` with stdin closed prints the `[ok]` row, `All docs for steady are up to date.` and the closing line, rc 0 — no reference row, a sentence false of steady's own document. `sync-update steady --check` prints the `[ok]` row and the closing line, no reference row, no sentence. #445 (`f4ij`, `e0ded298`) fixed the same verdict on `sync-check --report --ref` through `CheckPopulation.references_of`; sync-update's sentence still reads pair rows only.
    **Expected:** `sync-update <ref>` and `--check` print the ref's own reference rows (the rows `references_of` picks) through the same line sync-check prints, and the interactive sentence is withheld while any of them is not ok; the #395 ok-only rule for pair rows kept; no second copy of the rule; the row's own remedy is the instruction; red first over the #445 shape (drifted and re-baselined), a guard for an undeclared reference document; `--yes`, whole-project and sync-check outputs byte-identical save the row.
    **Workaround:** run `beadloom sync-check --ref <ref>` beside `sync-update`; its `[warn] <doc> (surface drift …)` row is the truth the sentence hides.
    **Bead:** `beadloom-m0eg` (filed by the coordinator on 2026-10-25 from the `f4ij` hand-off; S4; `d5i5` pass 3 and `7bi4` depend on it)
    **measured_on:** 2026-10-25 9.0.0 (the S4 code at `e0ded298`; three runs by the coordinator)

446. [2026-10-25] [LOW] bd stages the tracker export by itself, and the project's words say it only rewrites it

    **Severity:** low (nothing beadloom prints is false; a role agent's commit without `--only` would carry the export the coordinator is meant to land)
    **Command:** `git status --short .beads/issues.jsonl` before and after `bd comments add beadloom-f4ij "…"` (bd 1.0.4, no daemon)
    **Context:** `beadloom-i72n` hand-off finding F2 (`.beads/issues.jsonl` staged in the index with no `git add` by the bead), bisected by the coordinator at `cfcc4b3c`.
    **Issue:** with the export at ` M` (worktree changed, index equal to HEAD), `bd comments add` alone moved it to `M ` (staged); `git show`, `beadloom active-sync --check`, `beadloom waves`, `git log`, `bd show`, `bd ready --limit 0` and `beadloom landing-check` run afterwards changed nothing, and neither did `git commit --only <docs>` or `git commit --only .beads/issues.jsonl` with their pre-commit hook. The same `bd comments add` run while the export equalled HEAD left the path clean, so the staging is bd's flush of a changed export. The project layer of `.beadloom/flow/claude/CLAUDE.md` says 'bd rewrites `.beads/issues.jsonl` after every command, so a role agent releases the slot and leaves the export out of its commit', and the hook's active-sync paragraph says it 're-stages ONLY those of them this commit already stages' — both true, both silent about bd having staged the path first.
    **Expected:** the project layer says bd stages the export after a mutation and names `--only` as what keeps it out of a role agent's commit; the pre-commit hook (through the flow template it is composed from) prints one non-blocking line when a commit stages `.beads/issues.jsonl` beside other paths, and no line for the coordinator's export-only commit; a test over a scratch repository for both shapes, red first.
    **Workaround:** `git commit --only <paths>` in every role agent's commit, as the rules already say; `git restore --staged .beads/issues.jsonl` before a plain commit.
    **Bead:** `beadloom-8rth` (filed by the coordinator on 2026-10-25 from the `i72n` hand-off; S5)
    **measured_on:** 2026-10-25 bd 1.0.4 / beadloom 9.0.0 (tree at `cfcc4b3c`; one bisect of eight commands by the coordinator)

445. [2026-10-25] [MEDIUM] a narrowed report says 'All documentation of steady is up to date' while it lists steady's own document as drifted

    **Severity:** medium (a false user-visible verdict: the sentence names the ref, and a document the ref declares is drifted in the same report)
    **Command:** `beadloom sync-check --report --ref steady --project <git copy of the reference fixture, docs/steady.md given a first line `<!-- beadloom:watches=graph -->`, baselined, then a node appended to graph.yml>`
    **Context:** `beadloom-i72n` hand-off finding F1 (read from `_discover_reference_docs` in `doc_sync/engine.py`, which scans every `*.md` under the docs dir), measured by the coordinator at `9b11e922`.
    **Issue:** the narrowed report counts `ok | 1`, lists the project's 3 reference documents (`surface_drift | 2`, `ok | 1`), names `[warn] docs/steady.md (surface drift: watches=graph; run `beadloom sync-update docs/steady.md`)` under `### surface_drift rows` — and closes `All documentation of steady is up to date.`, rc 0. `docs/steady.md` is the document `graph.yml` declares for `steady`. The plain `sync-check --ref steady` prints the same `[warn] docs/steady.md` row above `Sync check of steady: 1 row(s): 1 ok`. The whole-project report withholds its sentence over the same drift. #442 (`i72n` call 1) let the reference rows decide the whole-project sentence only, because the narrowed report labels the drift as the project's; that holds for a reference document no ref declares and fails for one the ref declares.
    **Expected:** a reference row whose document is one of the ref's declared documents belongs to the ref's population and withholds `All documentation of <ref> is up to date.` as the project's reference rows withhold the project's sentence; the report says so in true words — the ref's reference rows counted and named as the ref's, or the sentence withheld with the drifted document named as the ref's (the bead picks, records the call); `--staged` reads the same way; one rule in one place (`CheckPopulation` or the engine's reference discovery knows which ref a reference document belongs to); a guard that an undeclared reference document's drift still does not withhold the narrowed sentence; whole-project reports byte-identical; SPEC, cli-commands DOC, CHANGELOG Fixed.
    **Workaround:** read the `### surface_drift rows` block before the closing sentence; a document named there that the ref declares makes the sentence false.
    **Bead:** `beadloom-f4ij` (filed by the coordinator on 2026-10-25 from the `i72n` hand-off; S4; `d5i5` pass 3 and `7bi4` depend on it)
    **measured_on:** 2026-10-25 9.0.0 (the S4 code at `9b11e922`; one build and five runs by the coordinator, `scratchpad/coord-f1/f1-after.txt`)

444. [2026-10-25] [LOW] two copies of the verdict list, and an import placed for a test

    **Severity:** low (code shape; no false output — a new verdict added to one list and not the other would be the failure)
    **Command:** read `application/ref_attestation.py` `POPULATION_STATUSES` beside `doc_sync/engine.py` `VERDICTS_WORST_FIRST`; read `_unchecked_line` in `services/commands/docsync.py`
    **Context:** `beadloom-d5i5` pass 2 (2026-10-25, over `cd214c6d`) Minor 3 and Nitpick 5, on `qi3l`.
    **Issue:** the seven verdicts are listed twice, in the closing line's order and worst first; `_unchecked_line` imports `why_not_checked` inside the function so a test's monkeypatch of the engine module reaches it (#419 call 8).
    **Expected:** one tuple is the source and the other derived from it, with a test that they hold the same set; the closing line and the report byte-identical; the import at module level and the test patching the name where it is read.
    **Workaround:** none needed.
    **Bead:** `beadloom-81s8` (filed by the coordinator on 2026-10-25 from the d5i5 pass-2 review; S5)
    **measured_on:** 2026-10-25 9.0.0 (the S4 code at `cd214c6d`; read by the review)

443. [2026-10-25] [LOW] `sync-update --check` drops the not-checked row `sync-check --ref` prints

    **Severity:** low (a missing row above an identical closing line; nothing false is printed)
    **Command:** after `beadloom reindex` over the every-verdict fixture: `beadloom sync-check --ref gone` beside `beadloom sync-update gone --check`
    **Context:** `beadloom-d5i5` pass 2 Minor 2 (on `tnyn`, `9r6o`), re-measured by the coordinator at `3ea05391`.
    **Issue:** `sync-check --ref gone` prints `[warn] gone: gone.md (not checked: no indexed code under 'src/gone/')`, the declared-surface warning and `Sync check of gone: 0 row(s): …`; `sync-update gone --check` prints the closing line alone, rc 0 both.
    **Expected:** `_check_only` prints the ref's unchecked rows through `_unchecked_line`, so the two commands print the same rows above the same line; the declared-surface warning under `--check` decided as #420 call 2 was and recorded; a scenario over the fixture's unchecked node holds byte-identical output for both.
    **Workaround:** run `sync-check --ref <ref>`.
    **Bead:** `beadloom-11i1` (filed by the coordinator on 2026-10-25 from the d5i5 pass-2 review; S5)
    **measured_on:** 2026-10-25 9.0.0 (the S4 code at `cd214c6d`, tree at `3ea05391`)

442. [2026-10-25] [MEDIUM] a narrowed report says 'All documentation is up to date' about one ref while the project is red

    **Severity:** medium (a false user-visible verdict: the sentence names no population, so a reader takes it as the project's; the project exits 2 at the same moment)
    **Command:** `beadloom sync-check --report --ref steady --project <git copy of the every-verdict fixture>` (line 16) beside `beadloom sync-check --project <the same>; echo $?`
    **Context:** `beadloom-d5i5` pass 2 Major 1 (on `qi3l`, `rrx9`), re-measured by the coordinator at `3ea05391`.
    **Issue:** the narrowed report is headed `## Beadloom Doc Sync Report of steady`, counts `ok | 1`, and closes `All documentation is up to date.` rc 0, while the whole project exits 2 over a missing and a stale pair; over the reference fixture the same command withholds the sentence because the project's `docs/overview.md` drifted although steady's row is ok — so the sentence is judged over one population's pairs and another's reference rows and names neither. The scenario at line 57 of `the_sync_check_report_names_every_verdict_and_its_population.feature` requires the false sentence. Nitpick 4 of the same review: a double blank line after the stale-remedy line.
    **Expected:** the closing sentence is built from `CheckPopulation` — `All documentation of <ref> is up to date.` / `… of the staged pairs …`, judged over the narrowed pair rows; the project's reference drift either applies to the whole-project sentence only or is stated separately as the project's (rulings (5) #421 and (9) #425), never silently withheld; `sync-update`'s `All docs for <ref> are up to date.` read beside it as one rule; whole-project reports byte-identical; the double blank line removed; SPEC, cli-commands DOC, CHANGELOG Fixed.
    **Workaround:** read the heading's `of <ref>` as the sentence's scope; check the exit code of the whole-project run.
    **Bead:** `beadloom-i72n` (filed by the coordinator on 2026-10-25 from the d5i5 pass-2 review; S4; `d5i5` pass 3 and `7bi4` depend on it)
    **measured_on:** 2026-10-25 9.0.0 (the S4 code at `cd214c6d`, tree at `3ea05391`; two runs by the coordinator)

441. [2026-10-25] [LOW] README.ru.md's freshness sentence undersells the badge

    **Severity:** low (positioning: the sentence is true of 9.0.0 and short of what the badge prints since S4; no false word)
    **Command:** read `README.ru.md` and `README.md` for the sentence that says a document is tagged with its freshness; `beadloom ci` leg `readme-pair`
    **Context:** raised by `beadloom-0abo` (S4W2) as a judgement call on 2026-10-24; the coordinator proposed the sentence on 2026-10-25 and the owner agreed.
    **Issue:** the badge reads 'устаревший', 'неполный', 'не проверен', 'код пропал' after #390/#409 (and 'not checked' for a node with no source after #438), and the README still promises a freshness tag.
    **Expected:** README.ru.md first: «каждый документ несёт вердикт проверки: свежий, устаревший, неполный, не проверенный, без кода», the words read against the badge's labels before writing; README.md brought into line by shape; the `readme-pair` leg green and quoted; no other README sentence touched; lands after #438 so the list is final.
    **Workaround:** none; a positioning gap.
    **Bead:** `beadloom-ngt9` (filed by the coordinator on 2026-10-25 on the owner's ruling; S5 tech-writer)
    **measured_on:** 2026-10-25 9.0.0 (the S4 code at `cd214c6d`; read, not run)

440. [2026-10-25] [LOW] an empty `--report` withholds its verdict and says nothing in its place

    **Severity:** low (nothing false is printed; a withheld verdict that is an absence rather than a statement)
    **Command:** `beadloom sync-check --report --ref NOPE --project <every-verdict fixture>`
    **Context:** #419 judgement call 6 (`qi3l`, 2026-10-25): 'up to date' needs at least one row and no unchecked node, so it is withheld over zero rows; the owner ruled on 2026-10-25 to keep it withheld and to say so.
    **Issue:** the empty narrowed report ends with its zero-count table and the unchecked note; no line says that nothing was judged, so the report reads like silence.
    **Expected:** one explicit line from the same closing-line object, naming the population (`CheckPopulation.of_clause`) and 'nothing judged', on every zero-row report (narrowed and whole-project); the every-verdict and reference whole-project reports byte-identical; `--json` and plain unchanged; SPEC, cli-commands DOC, CHANGELOG Fixed.
    **Workaround:** read the zero counts.
    **Bead:** `beadloom-ea6c`, closed 2026-10-25 as folded into #450 `beadloom-tek4` (one closing-line object writes the zero-row line and the exempt-row sentence; S4 there)
    **measured_on:** 2026-10-25 9.0.0 (the S4 code at `cd214c6d`)

439. [2026-10-25] [LOW] `--json`'s `scope` is a string the consumer has to parse

    **Severity:** low (an unreleased key; cheap now, Breaking after a release)
    **Command:** `beadloom sync-check --json --ref steady --staged --project <fixture>` → `"scope": "ref:steady+staged"`
    **Context:** #412 judgement calls 1–2 (`vb4b`, 2026-10-25): the coordinator proposed the string form and on 2026-10-25 called it a mistake — a mini-grammar (`:`, `+`) on the reader's side; the owner agreed.
    **Issue:** four string shapes (`project`, `ref:<id>`, `staged`, `ref:<id>+staged`) encode two facts a consumer wants as fields.
    **Expected:** `"scope": {"ref": "<id>" | null, "staged": true | false}` rendered by one `CheckPopulation` method; the #412 tests and scenarios move to the object; `--porcelain`'s `scope` record read and aligned or named as a different record; `--since` still carries none; public-api.md's key list, SPEC, ref-attestation DOC and the #412 CHANGELOG Added entry rewritten (nothing was released in between); lands before any release bead.
    **Workaround:** split on `+` and `:`.
    **Bead:** `beadloom-hux5` (filed by the coordinator on 2026-10-25 on the owner's ruling; S5, before the next release)
    **measured_on:** 2026-10-25 9.0.0 (the S4 code at `cd214c6d`)

438. [2026-10-25] [MEDIUM] the badge calls a document 'reference' where `sync-check` says 'not checked'

    **Severity:** medium (a false user-visible word — S4 by the owner's rule; placed by the owner as the first bead after `ze7s` once S4 is merged, so the S4 PR is not held)
    **Command:** `beadloom site build` (or the published-docs badge test) over a node that declares no `source:` beside `beadloom sync-check` over the same project
    **Context:** #409 judgement call 5 (`ndzb`, 2026-10-24): under the #390 ruling a document whose node declares no source stays `reference` although `sync-check` prints '(not checked: the node declares no source path)' for it; the owner ruled on 2026-10-25.
    **Issue:** two words for one state on two surfaces; the badge's 'reference' is not what the engine's `why_not_checked` says of the document.
    **Expected:** the badge prints '⚠️ not checked — the node declares no source path' through `why_not_checked`, one code path; `STATUS_REFERENCE` only for a document that watches a surface; the badge table test holds every not-checked reason the engine knows; the whole-site golden over the every-verdict fixture changes in that one row only; site DOC, SPEC badge paragraph, CHANGELOG Fixed.
    **Workaround:** read `sync-check`'s row.
    **Bead:** `beadloom-uoyf` (filed by the coordinator on 2026-10-25 on the owner's ruling; S4-ranked, after `ze7s`)
    **measured_on:** 2026-10-25 9.0.0 (the S4 code at `cd214c6d`; the rule read from #409's recorded call, to be measured first by the bead)

437. [2026-10-25] [MEDIUM] `sync-update --check` exits 0 over a pair `sync-check` fails on

    **Severity:** medium (a CI script built on `--check` is green over a missing or stale pair; the rows say so, the code does not)
    **Command:** `beadloom sync-update gone --check --project <every-verdict fixture>; echo $?` → the `[missing]` row and 0; `beadloom sync-check --ref gone --project <the same>; echo $?` → 2
    **Context:** Q2, #394 judgement call 4 (`9r6o`, 2026-10-24): exit-code parity named as the owner's option; the owner ruled for parity on 2026-10-25.
    **Issue:** `--check` prints each pair's verdict since #394 and exits 0 whatever they say.
    **Expected:** `--check` returns sync-check's codes by the rules ci-setup.md documents: 2 over stale or missing, 0 otherwise, 1 when it could not judge (an unknown ref prints the #420 lead with zero rows — whether that is 1 or 0 is stated in the SPEC); `--check --yes` (#397, rule-first) untouched; SPEC, ref-attestation DOC, cli.md, cli-commands DOC, ci-setup.md bullets, CHANGELOG Fixed with an Upgrading note.
    **Workaround:** use `sync-check --ref <ref>` for the code.
    **Bead:** `beadloom-5x5o` (filed by the coordinator on 2026-10-25 on the owner's ruling; S5)
    **measured_on:** 2026-10-25 9.0.0 (the S4 code at `cd214c6d`; the call recorded by 9r6o at `f990f5f3`, to be re-measured first by the bead)

436. [2026-10-25] [MEDIUM] a reindex re-baselines a pair whose code moved, so it reads `[ok]` unattested

    **Severity:** medium (an `[ok]` nobody earned: the false-fresh family, the permissive side of #361's fix)
    **Command:** over a git fixture: edit the document and the code, `beadloom sync-check`, `beadloom reindex`, `beadloom sync-check` — 9.0.0 read `[stale]` rc 2, `597t` and later read `[ok]` rc 0
    **Context:** Q1, #361/597t judgement call 3 (2026-10-24): the answer no longer depends on whether a check ran, but is the permissive one; the owner ruled on 2026-10-25 for the strict side.
    **Issue:** the reindex writes the current code hash as the pair's baseline even when the code moved since the last baseline, so the moved code is never compared with the document.
    **Expected:** the reindex (full and incremental) keeps the old code baseline when the code also moved, so the pair stays `[stale]` until `sync-update` attests it; red first over the git fixture (both sides edited → stale after reindex; attest → ok; code unchanged → unchanged verdict); the SPEC and the doc-sync README state when a reindex may re-baseline a pair; CHANGELOG Fixed.
    **Workaround:** attest explicitly after a reindex; do not trust `[ok]` right after one.
    **Bead:** `beadloom-5umo` (filed by the coordinator on 2026-10-25 on the owner's ruling; S5)
    **measured_on:** 2026-10-25 9.0.0 (the S4 code at `cd214c6d`; the before/after recorded by 597t at `1d83de6d`, to be re-measured first by the bead), 2026-10-28 (`58a45dd8`: the `x1dl` dev agent's F2 — the sync-check SPEC and the cli-commands DOC it edited read `[ok]` after a reindex with no attestation, one more instance)

435. [2026-10-25] [LOW] the tool that builds a clean room cannot remove one, so rooms outlive their beads

    **Severity:** low (disk, not a false word: 32 rooms with a `.venv` of 230–430 MB each, about 10 GB, under one session's scratchpad on 2026-10-25; the owner removes them by hand, one `rm -rf` per hand-off, because agents are not allowed `rm` and the coordinator must not delete on an agent's behalf)
    **Command:** `beadloom clean-room --help` (no removal option); `find <scratchpad> -type d -name 'room-beadloom-*' -exec du -sh {} \;`
    **Context:** raised by the owner on 2026-10-25 («Можем автоматизировать удаление такое?») after the `7sdl` and `tnyn` hand-offs each left a room; the coordinator proposed the tool's own removal over a blanket `rm` permission or a harness hook, and the owner ruled «ок, делаем!».
    **Issue:** `clean-room` builds a room, writes `.beadloom-room.json` (bead, room, project, commit, built_at, carried, interpreter, environment, …) and refuses a directory it did not create, but offers no way to remove a room it did; `--rebuild` is the only form that reads the record back. An agent whose `rm -rf` is denied (p6d4, tnyn) or who does not try (7sdl) leaves the room, and nothing reports it.
    **Expected:** (1) `beadloom clean-room <bead> --remove` removes the room derived from the bead (and `--at` when given) only when the directory holds a record whose `bead` is that bead; otherwise it refuses, names the directory and the reason, exits 1 and deletes nothing; it prints what it removed, the size and the instrument clause; (2) `beadloom clean-room prune [--at DIR] [--closed|--all] [--dry-run]` walks DIR for directories carrying a record, removes those whose bead the tracker reports closed (a bead the tracker cannot answer is kept and named; `--all` removes every recorded room), one line per room and a closing line counting rooms read, removed and kept, with the instrument clause; `--json` for both; (3) a directory without the record is never touched — a test plants a look-alike `room-<bead>` without one; (4) the shipped dev protocol's hand-off step says `beadloom clean-room <bead> --remove` before the report, and the project layer's 'Concurrent waves share one working tree' paragraph names it; (5) verdict-room and wave-plan documents, `guides/parallel-waves.md`, cli.md, cli-commands DOC, CHANGELOG Added.
    **Workaround:** the owner runs `find <scratchpad> -type d -name 'room-beadloom-*' -exec test -f '{}/.beadloom-room.json' ';' -print -prune -exec rm -rf '{}' +` by hand.
    **Bead:** `beadloom-iy7i` (filed by the coordinator on 2026-10-25 on the owner's ruling; S5, after the S4 merge)
    **measured_on:** 2026-10-25 9.0.0 (the S4 code at `cd214c6d`; `clean-room --help` and the scratchpad `find`)

434. [2026-10-25] [LOW] `sync-update --check` over a reference document ends in one row and silence

    **Severity:** low (a verdict without a population line or an instrument — nothing false is printed, and the exit code matches `sync-check`'s on surface drift; the instrument rule #374 and the counted leads of #412/#420 do not reach this path)
    **Command:** `beadloom sync-update docs/overview.md --check --project <a fresh tests/support/reference_document_project build>`
    **Context:** reported 2026-10-25 by `beadloom-tnyn` (S4) as finding F2 at `cd214c6d`; re-measured by the coordinator at `cd214c6d`.
    **Issue:** the run prints one line, `  [warn] docs/overview.md (surface drift: watches=graph; run \`beadloom sync-update docs/overview.md\`)`, and exits 0 — no closing line, no count of what it read, no `measured by` clause; `beadloom sync-check` over the same project prints the rows, the declared-surface warning and `Sync check: 1 row(s): …; measured by beadloom 9.0.0 from …`.
    **Expected:** the reference `--check` run closes with a line that names what it read (one reference document, its surface, its verdict) and the instrument, through the same closing-line object the other modes use; whether a drifted reference keeps exit 0 under `--check` is stated in the SPEC and not changed here.
    **Workaround:** run `beadloom sync-check` for the counted line.
    **Bead:** `beadloom-18hp` (filed by the coordinator on 2026-10-25 from the `tnyn` hand-back; S5)
    **measured_on:** 2026-10-25 9.0.0 (the S4 code at `cd214c6d`)

433. [2026-10-25] [LOW] the empty attesting runs of `sync-update` keep sentences of their own after #420

    **Severity:** low (two outputs with words no other sync-update mode uses and no instrument clause; nothing false is said; rule-first)
    **Command:** `beadloom sync-update NOPE --yes --project <git copy of the every-verdict fixture>`; `beadloom sync-update NOPE --project <the same> </dev/null`
    **Context:** reported 2026-10-25 by `beadloom-tnyn` (S4) as finding F1 at `cd214c6d`; re-measured by the coordinator at `cd214c6d`.
    **Issue:** `--yes` prints `No sync pairs found for NOPE; nothing to re-baseline.` and the interactive mode `No sync pairs found for NOPE.`, both exit 0, neither names the instrument; since #420 `sync-update NOPE --check` prints `Sync check of NOPE: 0 row(s): …; measured by …`, and every attesting run over matching pairs closes with `Sync update of <ref>: …`.
    **Expected:** the owner's word before code — (1) the empty attesting run closes with the counted closing line over zero rows from the same `CheckPopulation`/closing-line object (`Sync update of NOPE: 0 row(s) …; measured by …`); or (2) the sentence stays, carries the instrument clause and the SPEC names it as the one exception. Red first over both fixtures; guards that `--check` and the matching-pair runs are byte-identical.
    **Workaround:** none needed; the words are consistent within each mode.
    **Bead:** `beadloom-22i0` (filed by the coordinator on 2026-10-25 from the `tnyn` hand-back; S5, rule-first)
    **measured_on:** 2026-10-25 9.0.0 (the S4 code at `cd214c6d`)

432. [2026-10-25] [LOW] a test's verdict depends on where pytest keeps its temporary files

    **Severity:** low (a false red on any runner whose temp path names the tool — a scratchpad under a session directory named after this repository, a CI runner with its temp under the checkout; green on the default basetemp; the #431 family)
    **Command:** `.venv/bin/python -m pytest -p no:cacheprovider --basetemp=<a path containing the word beadloom>/bt tests/unit/application/waves/test_room_distribution.py -k test_the_hint_names_the_projects_sources_package_tests_and_interpreter`
    **Context:** reported 2026-10-25 by `beadloom-rrx9` (S4) as finding (a) at `73564924` (one red in two of its three suite runs, both under a scratchpad basetemp); re-measured by the coordinator at `73564924`.
    **Issue:** `assert not any("beadloom" in line for line in lines)` fails — the hint's lines carry the room path pytest handed the test, and that path contains the word; the same command with `--basetemp=/private/tmp/claude-501/coord432-bt` passes. The test means to check that the hint names the project's own sources, tests and interpreter rather than this tool, and reads the temporary path instead.
    **Expected:** the assertion checks the hint's words apart from the paths it was given (the room prefix stripped or substituted before the scan, or the specific words the hint must not carry named); green under both basetemps above; a second test fixes the rule by running the hint with a tmp_path that contains the word.
    **Workaround:** run the suite with a basetemp whose path does not contain `beadloom` (the Gate's does not).
    **Bead:** `beadloom-fnoc` (filed by the coordinator on 2026-10-25 from the `rrx9` hand-back; S5)
    **measured_on:** 2026-10-25 9.0.0 (the S4 code at `73564924`; two runs by the coordinator, one red and one green)

431. [2026-10-25] [LOW] a scenario-binding test failed once beside its neighbours and passed alone, with its collateral list truncated

    **Severity:** low (a test red once in one part of a 26-part run and green in three other places; a flake is a defect of the test, and its truncated list hid what else failed)
    **Command:** the shared-tree suite part p07 of `beadloom-7sdl` (the file list under the coordinator's scratchpad, `7sdl/`), `-p no:cacheprovider`
    **Context:** reported 2026-10-25 by `beadloom-7sdl` (S4) as finding 4 at `775441b4`.
    **Issue:** `tests/integration/graph/scenarios/test_bead14_s4_binding.py::TestTheScenariosExecute::test_a_step_the_suite_no_longer_implements_reddens_the_run` failed in p07 on the shared tree; the collateral failure list it printed was truncated; it passed alone, on p07's re-run, in the clean room and in the Gate worktree.
    **Expected:** the red is reproduced (p07's list in order, then the neighbours bisected), the shared state named (tmp path, cwd, environment, pytest-bdd registry, ordering) and removed by isolating it per test, not by a retry; the assertion prints its whole collateral list.
    **Workaround:** re-run the part.
    **Bead:** `beadloom-rzpw` (filed by the coordinator on 2026-10-25 from the `7sdl` hand-back; S5)
    **measured_on:** 2026-10-25 9.0.0 (the S4 code at `775441b4`)

430. [2026-10-25] [LOW] the GitLab template's `allow_failure: true` makes a run that could not judge the same warning as a stale pair

    **Severity:** low (a policy the two shipped templates now state differently: the action fails the check on exit 1 whatever `fail-on-stale` says since #426, the GitLab job warns; rule-first)
    **Command:** read `ci-templates/` GitLab template's `allow_failure:` beside its last `script:` line; run the script under `bash -eo pipefail` with a fake `beadloom` exiting 1 and 2
    **Context:** reported 2026-10-25 by `beadloom-7sdl` (S4) as finding 3 at `775441b4`, measured with a fake beadloom: the job's code is sync-check's (0, 1 or 2).
    **Issue:** `allow_failure: true` turns every non-zero code into a warning, so exit 1 (no index, an invalid ref — the run counted nothing) reads like exit 2 (a stale or missing pair).
    **Expected:** the owner's word before code — (1) `allow_failure: exit_codes: [2]`, so a check that could not run stays red and only the verdict is advisory, matching the action; or (2) both stay advisory and the template's comment and the guide say so. Whichever: the two templates state one policy in the same words, a test reads the template's `allow_failure` shape, and the guide's GitLab section follows (serialised with #427 on the guide).
    **Workaround:** set `allow_failure: exit_codes: [2]` in the adopter's copy.
    **Bead:** `beadloom-uiwv` (filed by the coordinator on 2026-10-25 from the `7sdl` hand-back; S5, rule-first)
    **measured_on:** 2026-10-25 9.0.0 (the S4 code at `775441b4`; the script's shape under `bash -eo pipefail`, locally)

429. [2026-10-25] [LOW] the GitLab template's comment line needs `curl` and `jq` before the check runs

    **Severity:** low (a job that ends 127 at the comment line before the check, on an image without the tools; whether `python:3.12-slim` lacks them is not measured — no docker daemon on the host)
    **Command:** the GitLab template's `script:` under `bash -eo pipefail` with `BEADLOOM_COMMENT=true`, a fake `beadloom` and no `curl` on PATH
    **Context:** reported 2026-10-25 by `beadloom-7sdl` (S4) as finding 2 at `775441b4`, measured with the fake PATH.
    **Issue:** the comment line runs before the sync-check line that decides the job's code; without `curl` the job ends 127 there and the check never runs.
    **Expected:** the fixing bead measures the image first (`command -v curl jq` in `python:3.12-slim`) and records the answer here; the comment line checks for its tools and prints a named skip without ending the job, or the template installs them and says so; the check runs on every path; a test runs the script text extracted from the template with and without a fake `curl`; the guide's GitLab section states the requirement.
    **Workaround:** leave `BEADLOOM_COMMENT` unset, or install `curl` and `jq` in the image.
    **Bead:** `beadloom-y0yb` (filed by the coordinator on 2026-10-25 from the `7sdl` hand-back; S5)
    **measured_on:** 2026-10-25 9.0.0 (the S4 code at `775441b4`; a fake PATH, not the image)

428. [2026-10-25] [LOW] no graph node owns `ci-templates/`

    **Severity:** low (a coverage gap on the shipped CI surface: no document pair, no scenario binding, `docs audit` blind to it; #426's behaviour test had to be a self-check)
    **Command:** `grep -rn ci-templates .beadloom/_graph/` — no hit; `beadloom ctx` for any node naming the directory — none
    **Context:** reported 2026-10-25 by `beadloom-7sdl` (S4) as finding 1 at `775441b4`, confirmed by the coordinator with grep.
    **Issue:** `ci-templates/action.yml` and the GitLab template are what `docs/guides/ci-setup.md` tells adopters to use, and no node declares the directory, so sync-check never pairs them with a document and a `.feature` file has nothing to bind to.
    **Expected:** a node declares `ci-templates/` with a document stating what each step and input does over every sync-check exit code (#424's words); the two new support modules (`tests/support/github_expressions.py`, `composite_action_run.py`) are bound to it; the #426 self-check becomes or is joined by scenarios bound to the node; lint, doctor and the coverage lint read clean; the guide links the document; the owner's word on the node's kind if the graph offers none that fits.
    **Workaround:** read the action file.
    **Bead:** `beadloom-229x` (filed by the coordinator on 2026-10-25 from the `7sdl` hand-back; S5)
    **measured_on:** 2026-10-25 9.0.0 (the S4 code at `775441b4`)

427. [2026-10-25] [LOW] the CI guide says 'stale' where the action and the Gate also fail over a missing pair

    **Severity:** low (sentences in a guide that name one of the two blocking verdicts; #424 corrected the exit-code bullets of the same guide and left these, which depend on #426's mechanism)
    **Command:** read `docs/guides/ci-setup.md` lines 21, 29, 59 and 174 at `28554b5b`
    **Context:** reported 2026-10-25 by `beadloom-p6d4` (S4W4) as finding 2 and judgement call 3, left untouched because the sentences mirror `ci-templates/action.yml`'s own input description.
    **Issue:** `| fail-on-stale | false | Fail the check if stale docs are found |`, the comment `Set to true to block merging on stale docs`, the GitLab sentence `Set allow_failure: false to block merging when docs are stale.` and the step table's `doc-code freshness (stale docs)` name 'stale' alone; #424 measured exit 2 over a stale or missing pair, and the Gate's sync-check leg blocks on both.
    **Expected:** after #426 lands, the guide's sentences are read against the action's input descriptions, the GitLab template and the Gate leg so the four agree, in sync-check's vocabulary; the guide states what the action does with the report once it is posted on every run. Tech-writer, docs only.
    **Workaround:** read the sync-check SPEC's verdict table.
    **Bead:** `beadloom-uxpr` (filed by the coordinator on 2026-10-25 from the `p6d4` hand-back; S5, after #426)
    **measured_on:** 2026-10-25 9.0.0 (the S4 code at `28554b5b`)

426. [2026-10-25] [HIGH] the shipped GitHub action's sync-check step dies at exit 2 before it records the code, so `fail-on-stale: false` and the report comment are false words

    **Severity:** high (the S1 gates-that-lie class on the shipped CI surface: the action's default `fail-on-stale: false` promises an advisory run and cannot deliver one; the `comment: true` report is never posted over the very pairs it exists to show; measured on the step's shape, not yet on GitHub)
    **Command:** `bash --noprofile --norc -eo pipefail step.sh` where `step.sh` is the two lines of the `sync-check` step with an exit-2 command in place of `beadloom sync-check --porcelain`; GitHub runs `shell: bash` with exactly those flags
    **Context:** reported 2026-10-25 by `beadloom-p6d4` (S4W4) as finding 1, read from `ci-templates/action.yml` lines 23–28; measured by the coordinator on 2026-10-25: step rc 2 and an empty `$GITHUB_OUTPUT`; the same script without `-e` exits 0 and writes `exit_code=2`.
    **Issue:** the step runs `beadloom sync-check --porcelain > /dev/null 2>&1` and then `echo "exit_code=$?" >> "$GITHUB_OUTPUT"` under `shell: bash`; at exit 2 `-e` ends the step before the echo, so the step fails regardless of `fail-on-stale`, the comment step (no `always()`) is skipped and the report written one line earlier is never posted, and the `fail-on-stale == 'true' && exit_code == '2'` step never runs.
    **Expected:** the step captures the exit code without ending and writes it on every exit; the comment step posts the report whether or not a pair is stale (still skipped on cancellation); the fail step reads the recorded code and the input's description says what it does over a missing pair (fails too — #424's words); a test runs the step's script text, extracted from the action file, under GitHub's bash flags with a fake `beadloom` exiting 0, 1 and 2, asserting the step's rc and the recorded line; the existing ci-templates tests audited; the action's input descriptions, the ci-templates documents and CHANGELOG Fixed state the mechanism; measured on GitHub if a PR of this slice can carry it (the repository's own workflows do not use the action — say so).
    **Workaround:** `fail-on-stale: true` gives the behaviour the step actually has; there is no workaround for the missing comment.
    **Bead:** `beadloom-7sdl` (filed by the coordinator on 2026-10-25 from the `p6d4` hand-back; S4, a false word on the shipped CI surface)
    **measured_on:** 2026-10-25 9.0.0 (the S4 code at `28554b5b`; the step's shape under `bash -eo pipefail`, locally)

425. [2026-10-25] [MEDIUM] `sync-check --report` never shows the reference-document rows, so 'up to date' can print beside a drifted reference document

    **Severity:** medium (a false green verdict in the report over the second population the plain run prints; read from the code by the reporting bead, not yet measured — the fixing bead measures it first)
    **Command:** `beadloom sync-check --report` over a project whose reference document's watched surface drifted, beside the plain `beadloom sync-check`
    **Context:** reported 2026-10-25 by `beadloom-qi3l` (S4) as finding F4 while making the report count every pair verdict (#419) at `a39a555b`.
    **Issue:** the report reads the pair rows and not the rows `check_reference_drift` produces — the `[ok]`/drift rows the plain run prints first, `summary.surface_drift` and `references` in `--json`; so the report's 'up to date' sentence is decided over the pairs alone.
    **Expected:** the report carries the reference rows — a count beside the pair table naming the population (reference documents; #421 decides their narrowing), and a section listing each drifted reference document in the plain run's words through the same formatter; 'up to date' prints only when the reference rows are clean too; the whole-project report over a project without reference documents is byte-identical to #419's; scenarios over a reference-bearing fixture (drifted and clean, plain beside report) and a guard over the every-verdict fixture.
    **Workaround:** read the plain `beadloom sync-check`.
    **Bead:** `beadloom-rrx9` (filed by the coordinator on 2026-10-25 from the `qi3l` hand-back; S4, a false verdict — measure first)
    **measured_on:** — (read from the code at `a39a555b`; to be measured by the bead)

424. [2026-10-25] [MEDIUM] the CI guide's exit-code bullets for `sync-check` say 0 is 'all documentation is up to date' and 2 is 'stale documentation found'

    **Severity:** medium (two false sentences in a guide under the unreleased version: exit 0 also covers unverified, incomplete, doc_changed, exempt and unchecked rows, and exit 2 is also returned over a missing pair)
    **Command:** read `docs/guides/ci-setup.md`, the `Exit codes:` list under the sync-check example (lines 502–505 at `a39a555b`)
    **Context:** reported 2026-10-25 by `beadloom-qi3l` (S4) as finding F2 in its consumers audit; confirmed by the coordinator at `a39a555b`.
    **Issue:** the bullets read `0 — all documentation is up to date`, `1 — error (database not found, etc.)`, `2 — stale documentation found`; measured on the every-verdict fixture (S4), 2 is returned for stale and missing pairs, and 0 over unverified, incomplete, doc_changed, exempt and unchecked rows.
    **Expected:** the three bullets state what each code covers in sync-check's vocabulary (2: a stale or missing pair; 0: no stale or missing pair, the other verdicts counted and printed without moving the code; 1: the run could not judge), read against the sync-check SPEC and the CLI's exit-code table so the three agree; the example block re-read beside the #419 report shape; the exit-code policy itself is Q2 and is not changed here. Tech-writer, docs only.
    **Workaround:** read `beadloom sync-check --help` and the sync-check SPEC.
    **Bead:** `beadloom-p6d4` (filed by the coordinator on 2026-10-25 from the `qi3l` hand-back; S4W4 tech-writer)
    **measured_on:** 2026-10-25 9.0.0 (the S4 code at `a39a555b`)

423. [2026-10-25] [MEDIUM] `sync-check --since <ref>` reads a pair whose code file is gone as `ok`

    **Severity:** medium (a false `ok` over a missing pair, the #407 family: the since mode derives ok/stale from a diff of two git trees, and a pair with no code on either side has no diff; rule-first)
    **Command:** `beadloom sync-check --since HEAD` over a git copy of `tests/support/every_verdict_project.py` whose `gone` pair's code file is absent at HEAD and in the tree
    **Context:** reported 2026-10-25 by `beadloom-qi3l` (S4) as finding F1 while measuring the report under `--since` at `a39a555b`.
    **Issue:** `--since HEAD` reads all 7 pairs `ok`, the `gone` pair included; the whole-project run reads that pair `missing`.
    **Expected:** the owner's word before code, beside #407 (the doc-baseline passes over a missing pair) and #408 (`--since` reads no shape) — (1) the since mode reports every pair's own verdict in sync-check's vocabulary and its summary counts them, so one pair reads the same under every mode; or (2) the since mode keeps ok/stale and its lead names the verdicts it did not read, so its `ok` reads as 'no diff' and not as 'fresh'. Whichever: a scenario over the git fixture holds the gone pair's row and the lead; the sync-check SPEC states the rule; the `--since` JSON contract `{total, ok, stale}` moves only under (1), with a CHANGELOG entry.
    **Workaround:** read the whole-project run.
    **Bead:** `beadloom-i12i` (filed by the coordinator on 2026-10-25 from the `qi3l` hand-back; S5, rule-first; re-rank to S4 flagged)
    **measured_on:** 2026-10-25 9.0.0 (the S4 code at `a39a555b`)

422. [2026-10-25] [LOW] the doc-sync README's sync-check flag table has no `--staged` row

    **Severity:** low (a documentation gap: the flag the pre-commit hook runs is absent from the table that lists the command's flags)
    **Command:** read the sync-check flag table in the doc-sync README beside `beadloom sync-check --help`
    **Context:** reported 2026-10-24 by `beadloom-vb4b` (S4) as finding F4; the bead edited the table's `--ref` row and the JSON key list for #412 and left the missing row as a finding, since it predates the bead.
    **Issue:** the table names the other flags and not `--staged`, which narrows the run to the pairs whose document or code is staged and prints the `Scoped to the commit:` line; the pre-commit hook runs `sync-check --staged --porcelain`.
    **Expected:** the table gains a `--staged` row stating what it narrows (pairs, not documents: a staged code file keeps its pair), what happens when git cannot answer (nothing narrowed), and the `scope` the JSON carries (#412); the row is read against the hook template so the two agree; `docs audit` and the readme-pair leg green. Tech-writer, docs only.
    **Workaround:** `beadloom sync-check --help`.
    **Bead:** `beadloom-te4y` (filed by the coordinator on 2026-10-25 from the `vb4b` hand-back; S5)
    **measured_on:** 2026-10-25 9.0.0 (the S4 code at `4c78afcc`)

421. [2026-10-25] [LOW] a narrowed sync-check run keeps the project's reference and unchecked rows beside its narrowed total

    **Severity:** low (every row is true and labelled; the summary's `references`, `surface_drift` and, under `--staged`, `unchecked` count the project's beside a narrowed `total` — two populations in one summary, the #412 class on the blocks #412 did not touch; rule-first)
    **Command:** `beadloom sync-check --ref NOPE` over this repository; `beadloom sync-check --staged --json` over a git copy of `tests/support/every_verdict_project.py`
    **Context:** reported 2026-10-24 by `beadloom-vb4b` (S4) as finding F2; measured by the coordinator on 2026-10-25 at `4c78afcc`: `--ref NOPE` prints eleven `[ok]` reference rows and `declared_docs: 147` beside `total: 0`.
    **Issue:** `check_reference_drift` runs over the project under every narrowing; `--ref` narrows the unchecked rows and `--staged` does not, so `summary.unchecked` counts the project's under `--staged`.
    **Expected:** the owner's word before code — (1) a narrowed run narrows the reference and unchecked rows to the ref's or the staged files' (a reference document narrowed by its watched refs or by being staged); or (2) the narrowed run keeps the project's reference and unchecked rows and labels them as the project's in the human output and in `--json` (a scope on each block, the #412 words). Whichever: `--staged` and `--ref` agree on the unchecked rows, the human output and `--json` say the same, a scenario over a reference-bearing fixture holds it, and the sync-check SPEC states the rule.
    **Workaround:** read the whole-project run.
    **Bead:** `beadloom-zmty` (filed by the coordinator on 2026-10-25 from the `vb4b` hand-back; S5, rule-first; re-rank to S4 flagged)
    **measured_on:** 2026-10-25 9.0.0 (the S4 code at `4c78afcc`)
    **Also (2026-10-25):** the #419 report (`a39a555b`) prints an `unchecked` row counting the project's nodes under `--staged`, as the human output does; `beadloom-qi3l` (F5) names it as this entry's question — the ruling covers the report's row too.

420. [2026-10-25] [LOW] a narrowed sync-check run that matches no pair prints `No sync pairs found` without the ref or the staging

    **Severity:** low (an unnamed population in the one sentence a narrowed run prints when it matched nothing; the same flag prints a sentence or a counted lead depending on whether the project declares reference documents)
    **Command:** `beadloom sync-check --ref gone --staged` over a git copy of `tests/support/every_verdict_project.py`; `beadloom sync-check --ref NOPE` over the fixture and over this repository
    **Context:** reported 2026-10-24 by `beadloom-vb4b` (S4) as finding F1; measured by the coordinator on 2026-10-25 at `4c78afcc`.
    **Issue:** over the fixture, which declares no reference documents, `--ref gone --staged` prints `No sync pairs found; measured by beadloom 9.0.0 from …` — no ref, no staging — while `--json` carries `"scope": "ref:gone+staged"`; over this repository, which declares reference documents, `--ref NOPE` prints the eleven reference rows and then `Sync check of NOPE: 0 row(s): …`; `sync-update NOPE --check` prints `No sync pairs found for NOPE.`.
    **Expected:** a narrowed run that matched no pair prints its lead from the same `CheckPopulation` #412 introduced (`Sync check of <ref>: 0 row(s): …` with the project's reach clause), whether or not the project declares reference documents; `sync-update`'s empty sentence takes its words from the same object; the whole-project sentence over a project with no pairs keeps its words; `--json` unchanged; scenarios over the fixture and over a reference-bearing fixture hold it, plus a guard that the whole-project empty sentence is byte-identical.
    **Workaround:** read `--json`'s `scope`.
    **Bead:** `beadloom-tnyn` (filed by the coordinator on 2026-10-25 from the `vb4b` hand-back; S4, the #412 class)
    **measured_on:** 2026-10-25 9.0.0 (the S4 code at `4c78afcc`)

419. [2026-10-25] [MEDIUM] `sync-check --report` says 'All documentation is up to date.' over a missing pair and counts only ok, stale and doc_changed

    **Severity:** medium (a false green verdict in the Markdown report, the #395 class: a missing, unverified, exempt or incomplete pair is absent from the status table, and the report closes 'All documentation is up to date.' whenever no row is stale)
    **Command:** `beadloom sync-check --report --ref gone` and `beadloom sync-check --report` over `tests/support/every_verdict_project.py`
    **Context:** reported 2026-10-24 by `beadloom-vb4b` (S4) as finding F3 (the heading names no population; the table counts only OK and Stale); the coordinator measured the verdict on 2026-10-25 at `4c78afcc`.
    **Issue:** the whole-project report over 8 rows (2 ok, 1 stale, 1 missing, 1 unverified, 1 exempt, 1 incomplete, 1 doc_changed) prints a status table of OK 2, Stale 1, Document changed 1 — four rows invisible; `--report --ref gone` over one missing pair prints OK 0, Stale 0 and 'All documentation is up to date.'; the heading `## Beadloom Doc Sync Report` names neither the ref nor the staging.
    **Expected:** the status table carries one row per verdict in sync-check's vocabulary and order; the 'up to date' sentence prints only when every row is ok or exempt; a missing, unverified, incomplete or doc_changed pair gets a section as the stale pairs do, or one table of the pairs that need attention, each with its verdict and reason; the heading names the population through #412's `CheckPopulation`, the same words as the human lead; a scenario over the every-verdict fixture holds the table, the sentence and the narrowed heading; the report's consumers are audited for the new rows; sync-check SPEC, cli.md, CHANGELOG Fixed.
    **Workaround:** read `beadloom sync-check` without `--report`.
    **Bead:** `beadloom-qi3l` (filed by the coordinator on 2026-10-25 from the `vb4b` hand-back; S4, a false verdict)
    **measured_on:** 2026-10-25 9.0.0 (the S4 code at `4c78afcc`)

418. [2026-10-24] [LOW] the Gate's room line names the extra `all` over an environment synced with six named extras

    **Severity:** low (a word in the room line a reader did not install; if `all` is a meta-extra of the six the word is derivable and true, but the line does not say it derived it)
    **Command:** `uv sync --frozen --extra dev --extra graphql --extra languages --extra mutation --extra tui --extra watch` then `beadloom ci`
    **Context:** noted 2026-10-24 by `beadloom-mtmh` (S4W3) in its Gate worktree of `42cfdbcb`.
    **Issue:** the room line read `Darwin arm64 · CPython 3.12.12 · 10 cores · extras all+dev+graphql+languages+mutation+tui+watch · locale utf-8 — 0 of 33 declared room(s) entered by this run`; `all` was not passed.
    **Expected:** the room line names how it told the extras apart (installed packages probed; a meta-extra counted present when every member is), in words or in the CI-gate SPEC sentence the line links to, or it names only the extras it can distinguish; a test over a simulated environment with the six members and without `all` fixes the words; the room-dependent assertions (#415's family) read the same derivation.
    **Workaround:** read `uv pip list` for what is installed.
    **Bead:** `beadloom-2o6m` (filed by the coordinator on 2026-10-24 from the `mtmh` hand-back; S5)
    **measured_on:** 2026-10-24 9.0.0 (the S4 code at `42cfdbcb`)

417. [2026-10-24] [MEDIUM] three SPECs of this repository are paired with no file, so an edit to their node's declared source never turns them stale

    **Severity:** medium (a sync-check silence — the false-stale family's mirror: `doctor.py`, the watcher and the search module can change and their SPECs read nothing; found through the badge figure, where the three nodes read 50%)
    **Command:** `beadloom sync-check --ref doctor` after editing the file the doctor node declares as its source; the same for `watcher` and `search`
    **Context:** reported 2026-10-24 by `beadloom-ect0` (S4) while counting each node's indexed files for the badge (finding 1), at `c4695920`.
    **Issue:** each of the three nodes declares a source file whose header carries `# beadloom:domain=<container>`, and another file is annotated for the node; `_code_files_of` (file-owner) gives a file to the node its annotation names, so the node's own declared file goes to the container and the SPEC is paired with no file.
    **Expected:** the owner's word before code — (1) a node's declared `source:` wins over the file's own annotation for that file, so the SPEC is paired with the file the graph says it documents; or (2) the annotation wins and `lint`/`doctor` names every node whose declared source file another node owns through an annotation; or (3) the three annotations are corrected here and a self-check holds that every node's declared source file is owned by that node. Whichever: a scenario holds it, the file-owner DOC and sync-check SPEC state the rule, and the three SPECs read stale after an edit to their file, measured before and after.
    **Workaround:** edit the annotation of the three files by hand to name their node.
    **Bead:** `beadloom-enyd` (filed by the coordinator on 2026-10-24 from the `ect0` hand-back; S5, rule-first; re-rank to S4 flagged)
    **measured_on:** 2026-10-24 9.0.0 (the S4 code at `c4695920`)

416. [2026-10-24] [LOW] the CHANGELOG's #390 entry states the badge order without `unchecked` after #409 placed it

    **Severity:** low (a sentence under the unreleased version that the shipped code will contradict: a reader of the release note meets two orders for one badge)
    **Command:** read `CHANGELOG.md`'s #390 (ky4s) entry beside its #409 (ndzb) entry
    **Context:** reported 2026-10-24 by `beadloom-ndzb` (S4), which added its own entry and left `ky4s`'s untouched (finding 4).
    **Issue:** the #390 entry says the badge names the worst row 'in the order `missing` > `stale` > `incomplete` > `unverified` > `doc_changed` > `exempt` > `ok`'; since `5f0e9d65` the order places `unchecked` after `incomplete`; its sentence about the document whose code is gone predates the not-checked case.
    **Expected:** the #390 entry states the order as it will ship and names the #409 entry for the addition; its gone-code sentence is re-read against #409 so the two entries do not describe one document differently; nothing else in the file moves. Tech-writer, CHANGELOG.md only.
    **Workaround:** read the #409 entry.
    **Bead:** `beadloom-mtmh` (filed by the coordinator on 2026-10-24 from the `ndzb` hand-back; S4W3)
    **measured_on:** 2026-10-24 9.0.0 (the S4 code at `5f0e9d65`)

415. [2026-10-24] [LOW] a scenario about installed extras fails in any environment that installs the `search` extra

    **Severity:** low (a red the code did not cause, in a developer's environment synced with `--all-extras`; the CI legs' extras do not hit it)
    **Command:** `uv sync --all-extras` then the Gate suite; `test_room_dependent_assertions.py`
    **Context:** reported 2026-10-24 by `beadloom-ndzb` (S4), whose first Gate worktree was synced with `--all-extras` (finding 3 and its deviation); the second sync with the legs' extras was green.
    **Issue:** `test_a_leg_installing_different_extras_is_not_entered_and_says_which` reads the host's installed extras and compares them with a CI leg's; with `search` installed it fails, and through `test_room_dependent_assertions.py` five simulated rooms (Darwin/3.12, Linux 3.10–3.13) go red.
    **Expected:** the scenario constructs the installed-extras set it compares against, so it is independent of the host; or it skips by name with the reason when the host's extras differ from a leg's and the room-dependent assertion names the skip; the testing guide states which; a guard runs it under a simulated `--all-extras` host.
    **Workaround:** sync with the legs' extras (dev, graphql, languages, mutation, tui, watch).
    **Bead:** `beadloom-s39m` (filed by the coordinator on 2026-10-24 from the `ndzb` hand-back; S5)
    **measured_on:** 2026-10-24 9.0.0 (the S4 code at `5f0e9d65`)

414. [2026-10-24] [LOW] `doc_sync/engine.py` is about 1924 lines after the not-checked sentence table joined it

    **Severity:** low (a cohesion smell of the kind BDL-083's PRD names, beside #398; no false output)
    **Command:** —
    **Context:** reported 2026-10-24 by `beadloom-ndzb` (S4), which moved the CLI's `_UNCHECKED_WHY` into the engine as `why_not_checked` beside `find_unchecked_doc_nodes` and `_unchecked_reason`, following the `DOC_CHANGED_DETAILS` precedent (finding 2).
    **Issue:** one module holds the pair check, the attestation, the doc_changed details and the whole not-checked family.
    **Expected:** the not-checked family becomes a module of its own in the doc-sync package (the lint boundaries decide the name); every caller imports from it; the suite's rows prove no output change; the formatting of moved code follows `ze7s`; the engine SPEC and doc-sync README name the module.
    **Workaround:** none needed.
    **Bead:** `beadloom-03ba` (filed by the coordinator on 2026-10-24 from the `ndzb` hand-back; S5, after `ze7s`)
    **measured_on:** 2026-10-24 9.0.0 (the S4 code at `5f0e9d65`)

413. [2026-10-24] [MEDIUM] the portal badge's coverage figure reads 100% for a node with no Python file at depth 0

    **Severity:** medium (a false number on the portal: a node whose code is Vue, TypeScript, Go, nested one directory down or absent reads 'coverage 100%' on every badge that shows the figure; #409 hid it on the not-checked badge only)
    **Command:** the portal badge over a node whose source directory holds no `*.py` file at depth 0
    **Context:** reported 2026-10-24 by `beadloom-ndzb` (S4), which omitted the figure on a `not checked` badge because 100% contradicted 'no indexed code' (judgement call 4), and found the same figure on every other badge of such a node (finding 1).
    **Issue:** `application/site/published_docs.py` `_node_coverage_pct` counts only `*.py` files directly in the source directory and returns 100.0 when it finds none.
    **Expected:** the figure counts the files the index holds for the node (every language the index parses, at any depth), its label names the population (the test fixes the words — e.g. `coverage 72% — 13 of 18 indexed files documented`), and when the index holds no file for the node the figure is omitted and the badge says why, never 100%; integration tests over a nested-Python node, a Vue/TS node and an empty node, red first; a guard that an ordinary Python node's percentage is unchanged; if a portal data file carries the percentage, Breaking with an upgrade step, else Fixed; site-generation SPEC, vitepress-site guide, `cli.md`, CHANGELOG.
    **Workaround:** none; read `beadloom status` for a node's coverage.
    **Bead:** `beadloom-ect0` (filed by the coordinator on 2026-10-24 from the `ndzb` hand-back; S4 — a false number; placement flagged to the owner)
    **measured_on:** 2026-10-24 9.0.0 (the S4 code at `5f0e9d65`)

412. [2026-10-24] [LOW] `sync-check --ref` and `--staged` count narrowed rows under a lead that names no ref and report the project's reach unlabelled

    **Severity:** low (the #410 sentence on another command: two populations in one line, the second unlabelled, and a lead that does not say the rows were narrowed; the numbers are true)
    **Command:** `beadloom sync-check --ref gone` over `tests/support/every_verdict_project.py`; the same with `--staged`
    **Context:** reported 2026-10-24 by `beadloom-3z7d` (S4) after giving `sync-update`'s per-ref lines and the MCP `summary` the labelled clause (`95552230`); `sync-check`'s own line was outside that bead.
    **Issue:** measured at `95552230`: `Sync check: 1 row(s): 0 ok, 0 stale, 1 missing, 0 unverified, 0 exempt, 0 incomplete, 0 doc_changed; untracked check read: 6 file(s) under 7 source(s), 20 extension(s), depth unlimited`; the `--json` summary has `total` 1 beside `untracked_check.files` 6 and `declared_docs` 7, with no field that says the rows were narrowed.
    **Expected:** a narrowed line names its population in its lead (`Sync check of <ref>:`, the lead `sync-update` already uses, and an equivalent for `--staged`) and labels the reach clause as the project's through the same function #410 introduced (`population_line`, `PROJECT_REACH_CLAUSE`) — one copy of the words; the whole-project line is byte-identical before and after; `--json` carries a field that names the population so the numbers read beside each other (the coordinator proposes `scope`; the owner may rename); scenarios over the every-verdict fixture for `--ref` and `--staged`, human and JSON, red first; sync-check SPEC, `cli.md`, the cli-commands DOC and CHANGELOG follow.
    **Workaround:** run `beadloom sync-check` without `--ref` for the project's line.
    **Bead:** `beadloom-vb4b` (filed by the coordinator on 2026-10-24 from the `3z7d` hand-back; S4, the #410 class; the JSON field flagged to the owner)
    **measured_on:** 2026-10-24 9.0.0 (the S4 code at `95552230`)

411. [2026-10-24] [LOW] one site build builds the published docs twice, and each build writes to the index

    **Severity:** low (no false output; an index written twice per site build and the section requirements read twice, found by the review while reading #390's code; predates `ky4s`)
    **Command:** `beadloom site generate` (or the service alias) with a counter on `check_sync` calls
    **Context:** reported 2026-10-24 by the `d5i5` review (Nitpick 5) over `71f2c0a7`.
    **Issue:** `application/site/generate.py` `_published_doc_slugs` calls `build_published_docs` a second time per build; each call runs `check_sync`, which records the observed hashes in `sync_state` and commits, and since `29c19f79` reads the section requirements.
    **Expected:** the published docs are built once per site build and the result handed to the slug reader and to the page builder; the site's files are byte-identical before and after, held by a test; the index is written once per build, held by a test counting the calls.
    **Workaround:** none needed.
    **Bead:** `beadloom-5odo` (filed by the coordinator on 2026-10-24 from the `d5i5` review; S5)
    **measured_on:** 2026-10-24 9.0.0 (the S4 code at `9d5110f4`)

410. [2026-10-24] [LOW] a per-ref closing line of `sync-update` reports the project's untracked-check reach beside one ref's count without saying so

    **Severity:** low (two populations in one sentence, the second unlabelled: a reader takes the project's reach as the ref's; the numbers are true, the attribution is not stated — the #181/#187 wording rule)
    **Command:** `beadloom sync-update gone --yes` over `tests/support/every_verdict_project.py`
    **Context:** reported 2026-10-24 by the `d5i5` review (Minor 2) over `71f2c0a7`; the line is `closing_line`/`population_line` of `application/ref_attestation.py`, printed by every per-ref mode since `9r6o`, `pnpr` and `9xb1`, and returned by the MCP tool as `summary`.
    **Issue:** measured: `Sync check of gone: 1 row(s) …; untracked check read: 6 file(s) under 7 source(s)` — the first clause counts one ref, the second counts the whole project.
    **Expected:** on a per-ref line the reach clause names its population in words (the project's), so each number says what it counts; the whole-project line is unchanged; the MCP `summary` follows through the same function (the twin-build test holds it); the wording test covers the per-ref form, red first; the sentences in sync-check SPEC, `cli.md` and `mcp.md` that quote the line follow.
    **Workaround:** read `beadloom sync-check` for the project's reach.
    **Bead:** `beadloom-3z7d` (filed by the coordinator on 2026-10-24 from the `d5i5` review; S4 — the coordinator chose labelling over dropping the clause, flagged to the owner)
    **measured_on:** 2026-10-24 9.0.0 (the S4 code at `9d5110f4`)

409. [2026-10-24] [MEDIUM] the portal's published-docs badge calls a document whose node declares a source with no indexed code under it 'reference — not tied to a code symbol'

    **Severity:** medium (a false word on the portal against the #390 ruling: the node declares `source:`, so the document is tied to code the index did not find, and `sync-check` says so in a `[warn] … (not checked: …)` row the badge never reads; 9.0.0 does the same under its old `untracked` token — unfinished work under the ruling, not a regression)
    **Command:** `beadloom reindex` then `beadloom sync-check` and the portal's badge over `tests/support/every_verdict_project.py`
    **Context:** reported 2026-10-24 by the `d5i5` review (Major 1) over `71f2c0a7`; `ky4s` (`29c19f79` + `4d6797b6`) built the badge over `check_sync`'s pair rows only.
    **Issue:** measured: `sync-check` prints `[warn] gone: gone.md (not checked: no indexed code under 'src/gone/')`; the badge for `gone.md` reads `📘 reference — overview/guide, not tied to a code symbol`. The 'not checked' rows come from `find_unchecked_doc_nodes`, which `_rows_by_doc` / `build_published_docs` do not call.
    **Expected:** under the #390 ruling (sync-check's words, one code path) a document whose node declares a source and has no indexed code under it is badged with sync-check's 'not checked' word and its reason, read from the same function; 'reference' stays for a document whose node declares no source; the order places 'not checked' where `ky4s`'s judgement call (3) put the unchecked class; a scenario over the every-verdict fixture after a reindex asserts the badge against sync-check's row for the same document; site-dashboard SPEC / published-docs DOC and `cli.md`'s badge sentence follow.
    **Workaround:** read `beadloom sync-check`'s `[warn] … (not checked: …)` rows.
    **Bead:** `beadloom-ndzb` (filed by the coordinator on 2026-10-24 from the `d5i5` review; S4, no new word — the #390 ruling)
    **measured_on:** 2026-10-24 9.0.0 (the S4 code at `9d5110f4`)

408. [2026-10-24] [LOW] `sync-check --since` reads no document shape, and the choice is named in code, not in the summary line

    **Severity:** low (a mode that measures less than the default one and says so to a reader of the source only; the default mode and the Gate read the shape, so the gap is the `--since` range check alone)
    **Command:** `beadloom sync-check --since <ref>` over a document that lost a required section between the two refs
    **Context:** reported 2026-10-24 by `beadloom-xr2i` (S4), whose self-check requires every `sync-check` run in `src/` to pass the section requirements or be named in `RUNS_WITHOUT_SECTION_REQUIREMENTS` (`application/doc_shape.py`); `check_sync_since` is the one named entry.
    **Issue:** the `--since` mode compares a document against a git ref and never reads its shape, so the lost section is `incomplete` in the default mode and fresh in this one; the summary line of `--since` says nothing about shape.
    **Expected:** the owner's word before code — either the `--since` mode reads the section requirements too (a lost section is `incomplete` there as well), or it stays range-only and its summary line states that the section requirements were not read, so a green is a measurement of what it read (#187, #181). Either way a scenario holds it, sync-check SPEC states it, and the list entry is removed or its reason quotes the ruling.
    **Workaround:** run `beadloom sync-check` without `--since` as well.
    **Bead:** `beadloom-i8r7` (filed by the coordinator on 2026-10-24 from the `xr2i` hand-back; S5, rule-first)
    **measured_on:** 2026-10-24 9.0.0 (the S4 code at `9d5110f4`)

407. [2026-10-24] [MEDIUM] the wave plan's doc-baseline check passes over a `missing` pair that `beadloom sync-check` fails on with exit 2

    **Severity:** medium (a `passed` the Gate contradicts: the plan clears a wave to start over a document the pre-push Gate will refuse; since `9d5110f4` the detail names the missing row, so the verdict is honest about what it judged — the question is whether it should judge it)
    **Command:** `beadloom waves <ids>` over `tests/support/every_verdict_project.py` with its stale node removed
    **Context:** reported 2026-10-24 by `beadloom-xr2i` (S4), which moved the check to `sync-check`'s reader (`read_pairs`) and made it count every verdict; it kept the failure rule as it found it — stale only — because changing what fails the check is a user-visible rule.
    **Issue:** the check judges the stale count alone. Measured at `9d5110f4`: over the full every-verdict project `doc-baseline: failed — 1 stale pair` naming `1 missing, 1 unverified, 1 exempt, 1 incomplete, 1 doc_changed`; with the stale node removed, `passed`, while `beadloom sync-check` over the same project exits 2 on the missing pair.
    **Expected:** the owner's word before code — either a missing pair fails the baseline like a stale one (the plan refuses what the Gate refuses), or the check stays stale-only and its line says so in words ('fails on stale only; the Gate also fails on missing'). Either way a scenario over the every-verdict fixture holds the rule, and wave-plan SPEC and `parallel-waves.md` state it.
    **Workaround:** run `beadloom sync-check` before `beadloom waves`.
    **Bead:** `beadloom-hd94` (filed by the coordinator on 2026-10-24 from the `xr2i` hand-back; S5, rule-first; re-rank to S4 flagged to the owner)
    **measured_on:** 2026-10-24 9.0.0 (the S4 code at `9d5110f4`)

406. [2026-10-24] [LOW] two same-named scenarios in different feature files collapse into one test, and the scenario-binding self-check fails on a count with no word about the cause

    **Severity:** low (a self-check whose failure names no cause: the difference of two counts, found by hand)
    **Command:** `uv run pytest tests/self_check` after adding a scenario whose name already exists in another feature file
    **Context:** hit 2026-10-24 by `beadloom-9xb1` (S4), whose first scenario name copied `pnpr`'s; the run read 959 against 960 and the cause was found by reading the two feature files.
    **Issue:** pytest-bdd names an outline's generated test after the scenario name, so two same-named scenarios produce one collected test; the self-check compares declared scenarios with collected tests and reports only the counts.
    **Expected:** the self-check lists scenario names that appear in more than one feature file and names each with both files in its failure message; a fixture with two same-named scenarios holds the message; the testing guide states that scenario names are unique across the tree and why.
    **Also:** on 2026-10-24 `beadloom-xr2i` found one collision already in the tree — 'a node reached through code edges only counts zero test edges and has no such heading' is declared in two feature files; the check fails on it on its first run, and the pair is renamed under the same bead.
    **Workaround:** grep the feature files for the duplicated scenario name.
    **Bead:** `beadloom-du14` (filed by the coordinator on 2026-10-24 from the `9xb1` hand-back; S5)
    **measured_on:** 2026-10-24 9.0.0 (the S4 code at `28a45c20`)
    **Also (2026-10-25):** a fourth collision, reported by `beadloom-qi3l` (F3) at `a39a555b`: the scenario name "a node reached through code edges only counts zero test edges and has no such heading" appears in `tests/acceptance/context-oracle/why/a_test_edge_is_shown_apart_by_why.feature` (line 25) and in `tests/acceptance/services/tui/a_test_edge_is_shown_apart_by_the_tui.feature` (line 44); confirmed by the coordinator with grep.

405. [2026-10-24] [MEDIUM] `mark_synced_by_ref` has no caller in `src/` and attests every pair of a ref, missing included, so any future caller brings the #399 crash back

    **Severity:** medium (a function that carries a known crash on a verdict the #395 rule names, alive in the engine with no caller — the crash is gone from every surface only because nothing calls it)
    **Command:** —
    **Context:** reported 2026-10-24 by `beadloom-9xb1` (S4) after moving the MCP tool to the scoped attesting function `pnpr` made (`28a45c20`), which left `mark_synced_by_ref` without a caller.
    **Issue:** the function writes a `sync_state` row for every pair of the ref; a missing pair has no code hash, so SQLite refuses the row (`NOT NULL sync_state.code_hash_at_sync`, #399). It also attests exempt and doc_changed pairs as current, against the rule.
    **Expected:** the owner's word before code — the coordinator recommends retiring it with its tests and the sentences that name it (doc-sync README, engine SPEC); if a reason to keep it is found, it refuses a missing pair with a named error, a test holds that, and its docstring says no surface uses it. A declared public item goes under Breaking with an upgrade step.
    **Workaround:** none needed; nothing calls it.
    **Bead:** `beadloom-gjo0` (filed by the coordinator on 2026-10-24 from the `9xb1` hand-back; S5, rule-first)
    **measured_on:** 2026-10-24 9.0.0 (the S4 code at `5c4c8f06`)

404. [2026-10-24] [LOW] the MCP tool listing still describes `mark_synced` as 'Mark doc-code pair as synchronized'

    **Severity:** low (a stale sentence an MCP client shows before the tool is called: since `5c4c8f06` the tool attests stale and unverified pairs only and names the rest)
    **Command:** list the MCP server's tools (`infrastructure/mcp_tools.py` holds the descriptions)
    **Context:** reported 2026-10-24 by `beadloom-9xb1` (S4), which rewrote the handler and `docs/services/mcp.md` but not the listing, outside its file.
    **Issue:** the listing's sentence describes the pre-#395 behaviour; nothing holds the listing to the handler.
    **Expected:** the description states the #395 rule in one sentence, derived from the same phrase the CLI uses where one exists; a test holds the listing to the handler's docstring or that phrase; every other tool description audited against its handler, each verdict reported.
    **Workaround:** read `docs/services/mcp.md`'s `mark_synced` entry.
    **Bead:** `beadloom-6zpt` (filed by the coordinator on 2026-10-24 from the `9xb1` hand-back; S5)
    **measured_on:** 2026-10-24 9.0.0 (the S4 code at `5c4c8f06`)

403. [2026-10-24] [MEDIUM] the MCP `mark_synced` tool crashes over a missing pair and attests exempt and doc_changed pairs as current

    **Severity:** medium (a false attestation on the MCP surface: a pair the #395 rule names and leaves is recorded as current by the tool, so the index then reads ok for a pair nobody brought current; over a `missing` pair the tool raises instead of answering)
    **Command:** the MCP `mark_synced` tool over `tests/support/every_verdict_project.py`
    **Context:** found 2026-10-24 by `beadloom-pnpr` (S4) over `e971d126` while making every CLI `sync-update` mode follow the #395 rule; the MCP surface was outside that bead's file.
    **Issue:** the tool calls `mark_synced_by_ref` with no scope. Measured: `sqlite3.IntegrityError` (NOT NULL `sync_state.code_hash_at_sync`) over a missing pair — the crash the CLI had before `28a45c20` — and `exempt` and `doc_changed` pairs attested as current.
    **Expected:** the owner's #395 ruling applied to the MCP surface (one reader, one attesting function for every surface): the tool reads the ref's pairs through the CLI's reader with the section requirements and attests through the function `pnpr` made (lifted to the application layer if the lint boundaries require), so it attests stale and unverified pairs only and names missing (no row written), exempt, doc_changed and incomplete in its result, counted by verdict like the CLI's closing line. The MCP documentation's `mark_synced` entry and the sync-check SPEC's surfaces sentence follow.
    **Workaround:** attest from the CLI with `beadloom sync-update <ref> --yes`.
    **Bead:** `beadloom-9xb1` (filed by the coordinator on 2026-10-24 from the `pnpr` hand-back; S4, reviewed by `d5i5`; `waves`: before `xr2i`)
    **measured_on:** 2026-10-24 9.0.0 (the S4 code at `28a45c20`)

402. [2026-10-24] [LOW] `build_published_docs` reads the hardcoded `project_root / 'docs'` while the engine resolves the documentation folder through `resolve_docs_dir`

    **Severity:** low (a silent omission, not a false word: a project whose documents are declared elsewhere gets a portal with no published-docs pages while `sync-check` judges those documents, so the portal and the check disagree on what the project's documents are)
    **Command:** `beadloom site` over a project whose config declares a documentation folder other than `docs/`
    **Context:** found 2026-10-24 by `beadloom-ky4s` (S4) over `7bc257fa` while making the badge call `check_sync` the way the CLI does.
    **Issue:** `application/site/published_docs.py` `build_published_docs` walks `project_root / "docs"`; the doc-sync engine finds the folder through `resolve_docs_dir`. Two resolvers for one question.
    **Expected:** the badge builder uses the engine's resolver; a test over a project with a declared non-default folder publishes its pages; the site-generation SPEC names the resolver.
    **Workaround:** keep the documents under `docs/`.
    **Bead:** `beadloom-nlop` (filed by the coordinator on 2026-10-24 from the `ky4s` hand-back; S5)
    **measured_on:** 2026-10-24 9.0.0 (the S4 code at `4d6797b6`)

401. [2026-10-24] [MEDIUM] surface drift is invisible to a fresh index, so the Gate on the PR can never fail on a document whose watched surface moved

    **Severity:** medium (a gate that cannot see a class of fact: the sync-check leg's green on CI is silent about surface drift, and the leg does not say so; the one place drift is ever caught is a developer's local database)
    **Command:** `beadloom sync-check` on the shared tree after a graph change, against the same command in a fresh worktree of the same commit
    **Context:** found 2026-10-24 by `beadloom-ky4s` (S4): its import gave the graph two `depends_on` edges (site-generation → doc-shape, → doc-shape-requirements); the shared tree prints seven `[warn] … (surface drift: watches=…graph…)` rows (README.md, README.ru.md, docs/architecture.md, docs/services/cli.md, the bdd-scenarios, parallel-waves and testing guides); the Gate worktree of the same commit prints none and reads 807 fresh.
    **Issue:** the watched surfaces' baseline lives only in the git-ignored index. A run that builds the index from nothing records the current surface as the baseline and has nothing to compare, and the leg's summary does not say that it had no baseline.
    **Expected:** a rule the owner gives before code — two shapes: the recorded surface (the watched surfaces' hashes per document) is written to a tracked file beside the graph so a fresh index inherits the baseline and CI compares against it; or the leg's summary states 'surface drift: no baseline in this index, not judged' whenever the index was built in the run, so the green is readable as a measurement of what it read. The present seven rows are cleared by hand in `beadloom-0abo` (S4W2).
    **Workaround:** read the shared tree's `sync-check` before the PR; it is the only surface that holds the fact.
    **Bead:** `beadloom-0qkv` (filed by the coordinator on 2026-10-24 from the `ky4s` hand-back; S5, rule-first; placement flagged to the owner)
    **measured_on:** 2026-10-24 9.0.0 (the S4 code at `4d6797b6`; the shared tree against a fresh worktree)

400. [2026-10-24] [LOW] the Gate's ownership report attributes a lint warning that existed before the commit to the bead that edited the node's SPEC

    **Severity:** low (an attribution that reads as cause: `features-have-bound-tests` on `doc-shape` was there before `ky4s` — the warning count is 62 before and after — and the report names `ky4s` its owner because the commit edited the node's SPEC)
    **Command:** `beadloom ci` over a commit that edits a file of a node carrying a pre-existing lint warning
    **Context:** found 2026-10-24 by `beadloom-ky4s` (S4) in its Gate run over `29c19f79`.
    **Issue:** the ownership report attributes a finding to the bead whose commit touched the node's files, without asking whether the same finding stood on the node before the commit. A bead that edits one caller list in a SPEC is named the owner of the node's missing scenario binding.
    **Expected:** a rule the owner gives before code — either the report compares each finding against the base (the same finding on the same node before the commit is 'present before', not owned), or its words state proximity, not cause ('on a node this bead touched; present before this commit'). The Gate SPEC's ownership rule follows.
    **Workaround:** read the lint warning count before and after.
    **Bead:** `beadloom-5hp4` (filed by the coordinator on 2026-10-24 from the `ky4s` hand-back; rule (a) by the owner's ruling of 2026-10-27 (question 2): the report compares each finding against the commit's base and names a finding present there `present before this commit`, not owned; the Gate SPEC's ownership rule follows; re-ranked S4 (`owned by <bead>` over a finding it did not introduce is a false word), P1, before `d5i5` pass 4; `d5i5` and `7bi4` depend on it; #457 folded in; the report's exact words are read before the fix; wave 1 at `4641487d`, claimed 2026-10-27; landed `2964a069` on 2026-10-28 by the dev agent alone on the tree: the base is the merge-base of HEAD and `scope_base`, checked out as a detached temporary worktree and run through the same steps under the current code; a finding matched one for one by kind, rule, severity, node, files and message (digit runs as one number) reads `present before this commit` and is owned by no bead; a base the Gate cannot read reads `not compared against the base: <reason>` and owns nothing; both counts on the owned line and in the JSON claim (`introduced`, `present_before`, `not_compared`), a `comparison` entry; 4 scenarios red first, 15 integration tests; this repository's `ci` at `2964a069`: `compared against 68e8aa8d`, `ryfg` 29 introduced, 929 present before and unattributed; a third instance measured on the way: in a depth-1 clone the boundary commit reads as adding every file, so the old code told `bd-1` `owned by bd-1: 7 finding(s)` — `not compared against the base … and this clone is shallow` now; `owned` under Breaking in CHANGELOG and `public-api.md` item 4 (call 13); closed)
    **measured_on:** 2026-10-24 9.0.0 (the S4 code at `29c19f79`), 2026-10-28 (`2964a069`)

399. [2026-10-24] [MEDIUM] `sync-update <ref> --yes` over a pair whose code file is gone crashes with IntegrityError, rc 1, empty stdout

    **Severity:** medium (a crash with no word on the one command that attests: the user asks to bring a ref current and gets a traceback; `beadloom-y1ew` held the `--pair` form since BDL-076 and the plain `--yes` form does the same)
    **Command:** `beadloom sync-update <ref> --yes` (also `--pair <doc>`, `--code <file>`) over a ref holding a `missing` pair
    **Context:** found again 2026-10-24 by `beadloom-9r6o` (S4) over `6cd53c60` in its audit of the `sync-update` modes; measured the same on the released 9.0.0.
    **Issue:** the attesting path writes a `sync_state` row for every pair of the ref, and a `missing` pair has no code hash to record, so SQLite refuses the row: `sqlite3.IntegrityError: NOT NULL constraint failed: sync_state.code_hash_at_sync`, rc 1, nothing on stdout.
    **Expected:** #395's rule applied: a `missing` pair is named — the gone code file and the edit that retires the pair — and never attested, so no row is written and the attestation of the ref's other pairs proceeds; the closing line states what was attested and what was named.
    **Workaround:** remove the gone file from the document's `code:` list (or the graph node's) and `beadloom reindex`, then attest.
    **Bead:** `beadloom-y1ew` (BDL-076's bead, amended by the coordinator on 2026-10-24 with the `--yes` and `--code` forms; depends on `beadloom-pnpr`, which carries the rule; closes with it or is re-measured against it)
    **measured_on:** 2026-10-24 9.0.0 (the released 9.0.0 and the S4 code at `6cd53c60`)

398. [2026-10-24] [LOW] `services/commands/docsync.py` is about 1870 lines holding four commands, the row formatter and the attesting logic

    **Severity:** low (a cohesion smell of the kind BDL-083's PRD names; no false output)
    **Command:** —
    **Context:** reported 2026-10-24 by `beadloom-9r6o` (S4), which made the row formatter (`_row_lines`, `_row_line`, `_row_text`, `_population_line`) and left it in the command module because moving it meant renaming about ten private names to public ones (the `hook_templates` precedent).
    **Issue:** one module holds the click wiring of four commands, the text of every sync row and the attesting logic; a change to a row's wording and a change to a command's options land in the same file, and `beadloom waves` serialises every bead that touches either.
    **Expected:** the row formatter and the attesting logic become modules of their own (the lint boundaries decide the package), the command module keeps the wiring; no output changes — the suite's rows are the proof; the formatting of moved code follows `ze7s`. Runs after #395 (the same file).
    **Also:** the `d5i5` review found on 2026-10-24 (Minor 4) that the one-claim rule has two copies — `_report_named` re-implements `is_named`, and the interactive path computes its own default claim and calls `attest_ref` directly instead of `attest_ref_rows`; one `default_scope` function in `ref_attestation` both paths use, under this bead.
    **Workaround:** none needed.
    **Bead:** `beadloom-s5kx` (filed by the coordinator on 2026-10-24 from the `9r6o` hand-back; S5, after `pnpr`)
    **measured_on:** 2026-10-24 9.0.0 (the S4 code at `f990f5f3`)

397. [2026-10-24] [LOW] the docs say `sync-update --check` 'never writes', and its pair path records the check's result as `sync-check` does

    **Severity:** low (a false sentence in the documents: the command does write — the same rows `sync-check` writes — so nothing is lost, but the reader is told otherwise; placed in S5 by the coordinator, the owner may re-rank)
    **Command:** `beadloom sync-update <ref> --check`, then read the index's `sync_state`
    **Context:** reported 2026-10-24 by `beadloom-9r6o` (S4) over `6cd53c60`; true before that bead and on 9.0.0.
    **Issue:** the doc-sync README and `cli.md` say `--check` 'never writes'. The pair path runs `run_sync_check`, which records the observed hashes and the status in `sync_state` and commits, exactly as `beadloom sync-check` does. It attests nothing, which is what the sentence meant.
    **Expected:** the owner chooses which side moves: the documents state what `--check` does (it records what it observed, like `sync-check`, and attests nothing), or `--check` reads without recording — then it opens the index read-only and the sync-check SPEC names the difference. The doc-sync README, `cli.md` and the cli-commands DOC follow.
    **Also:** the `d5i5` review measured on 2026-10-24 (Minor 3) that `sync-update <ref> --check --yes` writes an attestation — `Re-baselined moved: attested 1 pair(s)`, rc 0, on 9.0.0 and at `9d5110f4`; `pnpr` kept it on purpose. The reviewer's fix: refuse the combination. Part of the same ruling.
    **Workaround:** none needed; the write is the one `sync-check` makes.
    **Bead:** `beadloom-nuoc` (filed by the coordinator on 2026-10-24 from the `9r6o` hand-back; S5)
    **measured_on:** 2026-10-24 9.0.0 (the S4 code at `f990f5f3`)

396. [2026-10-24] [MEDIUM] `waves` calls `check_sync` without `section_requirements`, so an incomplete pair is fresh to it, and no list names the callers that skip the requirements on purpose

    **Severity:** medium (a verdict surface misses a verdict class: a pair `sync-check` reads `incomplete` is fresh to `beadloom waves`; the same omission #390 found in the portal's badge, which `ky4s` closes for that one caller)
    **Command:** `beadloom waves <ids>` over a project whose document in scope lacks a required section
    **Context:** found 2026-10-24 by `beadloom-9r6o` (S4) over `6cd53c60` while making `sync-update --check` pass the requirements `sync-check` passes (its 'five surfaces').
    **Issue:** `waves.py` calls `check_sync` with no `section_requirements`, so the incomplete verdict cannot arise there; nothing in code names the callers that skip the requirements deliberately, so a reader cannot tell an omission from a choice, and a new caller that passes nothing is not red.
    **Expected:** derived by the coordinator from the owner's #390 ruling (the badge and `sync-check` are one code path) and flagged to the owner: the project's section requirements are read once by the loader the CLI uses, every `check_sync` caller passes them — `waves` first — or is named in one place with its reason, and a test enumerates the callers so a nameless new one is red; every caller in `src/` audited and each one's choice reported. The sync-check SPEC's section-requirements paragraph and `cli.md`'s waves section follow.
    **Workaround:** read `beadloom sync-check` for the incomplete pairs; `waves` is not it.
    **Bead:** `beadloom-xr2i` (filed by the coordinator on 2026-10-24 from the `9r6o` hand-back; S4, reviewed by `d5i5`; wave 3 after `ky4s` and `pnpr`)
    **measured_on:** 2026-10-24 9.0.0 (the S4 code at `f990f5f3`)

395. [2026-10-24] [MEDIUM] `sync-update`'s attesting modes judge by `stale` alone: 'All docs for <ref> are up to date.' over a missing, unverified, exempt, doc_changed or incomplete pair

    **Severity:** medium (false words of the false-stale family's mirror on the command that attests: 'up to date' over a Gate-blocking `missing` pair; `--all --yes` closes 'no pair is still stale' with such a pair left and never reached)
    **Command:** `beadloom sync-update <ref>` (interactive), `--yes`, `--all --yes`, `--pair`, `--code` over a project with one pair of each verdict (`tests/support/every_verdict_project.py`)
    **Context:** found 2026-10-24 by `beadloom-9r6o` (S4) over `6cd53c60` in the audit of the other `sync-update` modes #394 asked for; `--check` is fixed by `f990f5f3`, the attesting modes were outside that bead's rule.
    **Issue:** (a) the interactive run prints 'All docs for <ref> are up to date.' when no pair is `stale`, whatever the other pairs read; (b) `--all --yes` selects refs by `status == stale` only, so a ref whose only bad pair is `missing` is never reached, and the run closes 'Re-checked after attesting: no pair is still stale.' with that pair left; (c) `--yes` over unverified, exempt or incomplete refs says 'no pair … is stale, so no document has been revised' and names no other verdict; (d) the attesting and interactive paths call `run_sync_check` without the section requirements `sync-check` and `--check` pass, so `incomplete` never reaches them; (e) the reference-doc row is worded `[warn] … (surface drift: …)` by `sync-check` and `[surface drift] … watches …` by `--check`; (f) `--yes` over a `missing` pair crashes (#399, `y1ew`).
    **Expected:** the owner's rule of 2026-10-24 (the coordinator's proposal accepted): every `sync-update` mode reads its pairs through the one reader with the CLI's section requirements, prints each pair's row through `sync-check`'s formatter, and attests only what an attestation can bring current — `stale` (the person read the document against the moved code) and `unverified` (the person records the baseline) — while the others are named and left: `missing` names the gone file and the edit that retires the pair, `exempt` is named as exempt, `doc_changed` names the reindex, `incomplete` names the missing sections; `--all` selects every ref holding an attestable or a named pair; 'up to date' only when every pair reads ok; the closing line counts by verdict and states what was attested, what was named and what remains. The sync-check SPEC, doc-sync README, `cli.md` and the cli-commands DOC follow.
    **Workaround:** read `beadloom sync-check` first and attest by `--pair`.
    **Bead:** `beadloom-pnpr` (filed by the coordinator on 2026-10-24 from the `9r6o` hand-back; S4, rule-first, reviewed by `d5i5`; wave 2 after `ky4s`; `y1ew` and `s5kx` depend on it)
    **measured_on:** 2026-10-24 9.0.0 (the released 9.0.0 for (f); the S4 code at `f990f5f3` for the rest)

394. [2026-10-24] [MEDIUM] `sync-update --check` prints `[ok]` for a missing or unverified pair

    **Severity:** medium (a false word: a `missing` pair blocks the Gate and the command that shows what would be attested calls it ok)
    **Command:** `beadloom sync-update --check` over a project with a `missing` or `unverified` pair
    **Context:** found 2026-10-24 by `beadloom-597t` (S4) over `924ee84d` while giving the `doc_changed` verdict its own row in that mode.
    **Issue:** `services/commands/docsync.py`'s `--check` mode has rows for ok, stale and (since `597t`) doc changed; every other verdict falls into `[ok]`.
    **Expected:** the owner's standing rule of the family applied: each row names the pair's own verdict in `sync-check`'s vocabulary through the same formatter, the closing line counts by verdict; the other `sync-update` modes audited for the same shape.
    **Workaround:** read `beadloom sync-check` for the verdict.
    **Bead:** `beadloom-9r6o` (filed by the coordinator on 2026-10-24 from the `597t` hand-back; S4, reviewed by `d5i5`)
    **measured_on:** 2026-10-24 9.0.0 (the S4 code at `5711e41c`)

393. [2026-10-24] [MEDIUM] the separator check that read most of the index clean emits only NOT_RUN rows, so the partly-run rule still calls it 'not run'

    **Severity:** medium (a false word of the #387 family left after the fix: a check that read three of four tables is named 'not run'; `9 check(s) clean; 1 check(s) not run (index_separator)` on vvxy's fixture)
    **Command:** `beadloom doctor` over an index with one unreadable table and clean others
    **Context:** found 2026-10-24 by `beadloom-2hd2` (S4) while applying the owner's #387 rule, which classifies a check by its rows.
    **Issue:** `_check_index_separator` (`application/doctor.py` at `cd55434b`) emits no OK row when it has a NOT_RUN row — a clean table leaves no row — so the row set says nothing about the tables it read, and `checks_partly_run` cannot name it. Before S4 the check printed `[ok] Every indexed path is POSIX.` for a clean index, so the fact of reading was once a row.
    **Expected:** derived from the owner's #387 ruling (the rule applies to what the check did, not to whether it found something): a check that read something states what it read in an OK row beside its NOT_RUN rows — the separator check names the tables it read — so the row set carries the fact and the check reads partly run; a check that read nothing stays 'not run'; every other check that can emit NOT_RUN audited for the same gap. The doctor SPEC and `cli.md` follow.
    **Workaround:** read the NOT_RUN row's text, which names the tables read.
    **Bead:** `beadloom-2w8u` (filed by the coordinator on 2026-10-24 from the `2hd2` hand-back; S4, reviewed by `d5i5`)
    **measured_on:** 2026-10-24 9.0.0 (the S4 code at `cd55434b`)

392. [2026-10-24] [MEDIUM] a document edited after the index, over unchanged code, reads `stale (hash_changed)` on every pair until a reindex

    **Severity:** medium (a false word of the false-stale family: the user has just brought a document current and `sync-check` answers `stale`, exit 2, for every pair of it; the remedy is a reindex, which the row does not name; the same on the released 9.0.0)
    **Command:** edit a document alone, then `beadloom sync-check` before `beadloom reindex`
    **Context:** observed independently on 2026-10-24 by `beadloom-n2io` (S4W, the monorepo fixture) and `beadloom-3tnn` (S4: 21 pairs of `docs/domains/doc-sync/README.md` after a document-only edit). The coordinator first judged it the process's design (CLAUDE.md prescribes the reindex) and withdrew that on the owner's question: the fact is right, the word is not.
    **Issue:** the engine compares the document's current hash with the recorded one and names any difference `stale (hash_changed)`, whether the code moved after the document or the document after the code. In the second case nothing is stale — the document is newer than the code it describes — and after a reindex the pair reads ok (5lnh's rule resets the code baseline when the document's hash differs). So the only effect of the verdict is a false word and a false exit 2 between the edit and the reindex.
    **Expected:** the owner's rule of 2026-10-24: such a pair is not stale; its row carries a reason of its own (the document changed after the index was built) and names the reindex; the summary line counts those rows in a bucket of their own; a row of that kind alone does not move the exit code to 2; one reader serves `sync-check`, `--since`, `sync-update`, the MCP rows and the pre-commit hook; `status`'s stale count excludes them. The doc-sync documents, `cli.md`, `mcp.md` and `public-api.md` (an exit-code move) follow.
    **Workaround:** `beadloom reindex` after editing a document, before `sync-check`.
    **Bead:** `beadloom-597t` (filed by the coordinator on 2026-10-24; S4, the rule given by the owner the same day; reviewed by `d5i5`)
    **measured_on:** 2026-10-24 9.0.0 (the released 9.0.0 and the S4 code at `cdf043cb`)

390. [2026-10-24] [MEDIUM] the portal's published-docs badge calls a document whose pair is missing, unverified or exempt 'reference — not tied to a code symbol'

    **Severity:** medium (a false verdict on the portal: a `missing` pair blocks the Gate and reads as 'reference' on the page; an `unverified` or `exempt` pair reads the same; the answer also depends on the order of the document's rows)
    **Command:** `beadloom site` (the published-docs pages' badge) over a project with a document whose pair is `missing`, `unverified` or `exempt`
    **Context:** found 2026-10-24 by `beadloom-3tnn` (S4) over `bed92840` while making the published-docs reason docstring state what the code does — and the code does this.
    **Issue:** `application/site/published_docs.py` `build_published_docs` (at `cdf043cb`) names a document `reference — not tied to a code symbol` whenever its chosen row is neither `stale` nor `ok`, so `unverified`, `missing` and `exempt` rows all read as reference. The chosen row depends on order: a later stale row wins, otherwise the first row stands. Since `qvmp` moved sibling pairs to `unverified`, more documents read as reference. The badge also calls `check_sync` without `section_requirements`, unlike the CLI, so `incomplete` rows never reach it — 'the same code path as sync-check' holds only in part.
    **Expected:** a rule the owner gives before code — the coordinator's proposal: the badge names the row's own verdict, the document's worst recorded verdict in the order missing > stale > incomplete > unverified > ok, `exempt` named as exempt, and 'reference' only for a document tied to no code; the badge reads `check_sync` with the `section_requirements` the CLI passes. The site-generation SPEC's badge rule and `docs/guides/vitepress-site.md` follow.
    **Workaround:** read `beadloom sync-check` for the verdict; the badge is not it.
    **Bead:** `beadloom-ky4s` (filed by the coordinator on 2026-10-24 from the `3tnn` hand-back; S4, rule-first, reviewed by `d5i5`)
    **measured_on:** 2026-10-24 9.0.0 (the S4 code at `cdf043cb`)

391. [2026-10-24] [LOW] the dashboard's AlertBanner still says 'stale docs' against the pair-counting ruling, and six scaffold comments and test titles keep the document wording

    **Severity:** low (no false verdict: the banner's counts are pair counts; the word lags the ruling of entry 362)
    **Command:** the portal dashboard's all-clear banner
    **Context:** found 2026-10-24 by `beadloom-3tnn` (S4) over `bed92840` while bringing the viewer legend and the impact risk to the pair wording.
    **Issue:** `site_scaffold/.vitepress/theme/widgets/dashboard/ui/AlertBanner.vue:39` prints 'All clear — no … stale docs …'; `stylesheet.js:13`, `node-status.spec.js:12,25,113`, `filters.spec.js:123,132`, `impact.spec.js:126,135` and `support/viewer.js:155` say 'stale docs' in comments and test titles.
    **Expected:** the banner's text derived from the overview line's phrase, as the legend now is; the comments and titles renamed; the banner text pinned.
    **Workaround:** none needed.
    **Bead:** `beadloom-wthf` (filed by the coordinator on 2026-10-24 from the `3tnn` hand-back; deferred to S5 after the S4 merge)
    **measured_on:** 2026-10-24 9.0.0 (the S4 code at `cdf043cb`)

389. [2026-10-24] [LOW] three strings inside the code still describe the pre-S4 behaviour

    **Severity:** low (no verdict is false: two docstrings and one legend label lag the code; the git-root DOC and the overview line already say the current thing, so the code's own words disagree with the documents that describe it)
    **Command:** `grep -n "git show" src/beadloom/infrastructure/git_root.py src/beadloom/services/commands/docsync.py`; the portal's graph viewer legend
    **Context:** found 2026-10-24 by `beadloom-n2io` (S4W) over `3b9c3621` while bringing the documents to the S4 code: three hand-offs addressed to the tech-writer live in code, which that role does not edit (`docs/` only), so they were reported and left.
    **Issue:** (1) `infrastructure/git_root.py:7` and `services/commands/docsync.py:449` (at `03f7344e`) say `sync-check --since` reads the other side through `git show`; since S4 it reads `git cat-file --filters` (`doc_sync/engine.py:1028`), and the git-root DOC was changed to say so — the docstrings now contradict the DOC. (2) The viewer legend `stale docs` (`site_scaffold/.vitepress/theme/entities/graph-nodes/model/node.js:25,75`) kept the document wording after `r9t5` made the portal count pairs (entry 362); the overview line says pairs, the legend says docs. (3) `site/published_docs.py`'s reason docstring, `qvmp`'s hand-off, describes the reason as it was before S4.
    **Expected:** the docstrings name `git cat-file --filters`; the legend uses the overview line's wording; the published-docs docstring states what the code does now; the legend label pinned by a test.
    **Workaround:** none needed — the documents under `docs/` are right; the code's own words are what lag.
    **Bead:** `beadloom-3tnn` (filed by the coordinator on 2026-10-24 from the S4W hand-back; S4, reviewed by `d5i5`)
    **measured_on:** 2026-10-24 9.0.0 (the S4 code at `03f7344e`)

387. [2026-10-24] [MEDIUM] doctor's closing line and the portal's Doctor card call a check that ran in part 'not run' while still counting its warnings

    **Severity:** medium (a population line that contradicts itself: `0 check(s): 0 error(s), 2 warning(s), 0 info; 1 check(s) not run (index_separator)` counts two warnings from zero checks; the card says the same through the same function)
    **Command:** `beadloom doctor` over an index with two backslash paths in readable tables and one table it cannot read
    **Context:** found 2026-10-24 by `beadloom-law7` (fourth run) over `940715cc`, ruling on `beadloom-zw6d`'s judgement call (f): since `zw6d` the separator check keeps the warnings of the tables it read beside the NOT_RUN row for the table it could not, and `checks_not_run` names any check with a NOT_RUN row.
    **Issue:** `application/doctor.py` :882–:883 and :893 (at `c0c27f4a`): `doctor_summary` leaves a check named by `checks_not_run` out of N while its warning rows stay in the counts; the portal's card reads the same names.
    **Expected:** the reviewer's rule, to be confirmed by the owner before code — a check whose rows are all NOT_RUN is 'not run'; a check with both kinds of row is counted among the checks that ran and named in a 'partly run' clause (`10 check(s): 0 error(s), 2 warning(s), 0 info; 1 check(s) partly run (index_separator)`); `doctor_summary` and the card read it through one shared function beside `checks_not_run`; the Gate already says PARTLY CHECKED for the issue log; red first by assertion on the pinned shape; the doctor SPEC, the site-generation SPEC and `dashboard-data.md` follow.
    **Workaround:** read the rows above the closing line.
    **Bead:** `beadloom-2hd2` (filed by the coordinator on 2026-10-24 from the fourth `law7` run; S4, after `n2io` lands, reviewed by `beadloom-d5i5`, which `7bi4` depends on; the rule asked of the owner)
    **measured_on:** 2026-10-24 9.0.0 (the S4 code at `c0c27f4a`)

388. [2026-10-24] [LOW] a Go package whose files have two owners is attributed by file-name order

    **Severity:** low (a corner the one-owner fix of entry 383 opened: a package split across two nodes — one file annotated away — gets the edge of whichever file sorts first; on `main` and at `60a1f566` the same shape gave the package's source owner, so the answer moved without a rule behind it)
    **Command:** `beadloom reindex` on the three-node Go fixture with `a_dock.go` annotated `// beadloom:domain=anchor` beside an unannotated `berths.go`
    **Context:** found 2026-10-24 by `beadloom-law7` (fourth run) over `940715cc`, reading `beadloom-4epc`'s judgement call (a), which deferred the case without a reason or an entry. Reviewer's probe: the session scratchpad, `law7-run4/probe/go_mixed.py`.
    **Issue:** `graph/import_resolver.py` `resolve_go_import` (:1056–:1058 at `c0c27f4a`) takes the package's first non-test `.go` file in name order and answers its owner through `FileOwnership.owner_of`; `a_dock.go` sorts before `berths.go`, so `ledger → berths` becomes `ledger → anchor`. `resolve_jvm_import` returns None when the folder owners disagree (:1133–:1136).
    **Expected:** the owner's rule of 2026-10-24 (full work, not the None of the JVM resolver, which drops a true edge): a Go import names a package and the importer depends on the identifiers it uses from it, so the resolver reads the identifiers used through the package alias, finds the package file that declares each, and answers that file's owner — one edge per distinct owner; a package of one owner answers as today; an identifier declared in no file of the package answers the directory's one owner if there is one, else no edge, and the reindex report names the import and the identifier; the import-resolver SPEC and the graph README follow.
    **Workaround:** keep one Go package in one node.
    **Bead:** `beadloom-qzau` (filed by the coordinator on 2026-10-24 from the fourth `law7` run; S5, the rule given by the owner on 2026-10-24: attribution by the symbols the importer uses)
    **measured_on:** 2026-10-24 9.0.0 (the S4 code at `c0c27f4a`)

386. [2026-10-24] [LOW] a site build over an index of an older shape fails with a traceback from the lint step instead of naming the shape

    **Severity:** low (an honest error, no false verdict: `build_dashboard_data` raises `LintError: index cannot be read (no such column: file_path)`, so the portal is not built at all; `doctor` over the same index names the separator check as not run and exits 0)
    **Command:** `beadloom site` (or the dashboard data file) over an index whose `code_imports` table lacks `file_path`
    **Context:** found 2026-10-24 by `beadloom-zw6d` at `c0c27f4a` while making the portal's Doctor card name a check doctor did not run (entry 384); the review's own shape could not reach the card end to end, so the scenario used `sync_state` without `code_path` instead.
    **Issue:** the lint step of the dashboard build reads `code_imports.file_path` and raises before doctor runs, so an index an older Beadloom wrote stops the build with a traceback rather than a row.
    **Expected:** a site build over an index of an older shape names the shape and the command that brings it current (`beadloom reindex --full`) as one row of the build's report; red first by assertion on the monorepo fixture with the column dropped.
    **Workaround:** `beadloom reindex --full` before `beadloom site`.
    **Bead:** `beadloom-up9a` (filed by the coordinator on 2026-10-24 from the hand-back of `beadloom-zw6d`; deferred to S5)
    **measured_on:** 2026-10-24 9.0.0 (the S4 code at `c0c27f4a`)

383. [2026-10-24] [HIGH] the Go import resolver attributes a package import by source alone, so an annotated Go file has two owners in one graph

    **Severity:** high (a false edge in the graph: one file attributed to two nodes in one run — the #342 class `beadloom-swov` closed for every other resolver; `sync-check`, `why`, `lint` and the viewer all read the edge as real)
    **Command:** `beadloom reindex` on a three-node Go project with `berths.go` annotated `// beadloom:domain=anchor`
    **Context:** found 2026-10-24 by `beadloom-law7` (third run) over `60a1f566` while reading the sentence `beadloom-mgux` added to the graph README (:135) — "a Go package, a Swift target and the folders of a declared JVM package name a directory, so no annotation can claim them"; for Go the reason is false. Reviewer's probe: the session scratchpad, `law7-run3/probe/go_owner.py`.
    **Issue:** `graph/import_resolver.py` `resolve_go_import` (:1021–:1051 at `5129ab73`) finds the package's first non-test `.go` file and asks `infrastructure/repository.get_owning_ref_id` for its owner — the most specific `source` — while the indexer reads `// beadloom:` annotations in Go and `FileOwnership.owner_of` is the ruled one ownership rule since `swov`. On the fixture the edges are `anchor → ledger` (the file's own import, by its annotation) and `ledger → berths` (the import of that file's package, by its source). The resolver's docstring still says "the one ownership rule". Swift (:1087) and the JVM (:1127) look up folders, so the sentence holds for them.
    **Expected:** `resolve_go_import` takes `*, owners: FileOwnership | None = None` like the relative and JVM resolvers and answers through `owners.owner_of(...)`; the caller passes the run's `owners`; one owner on the fixture, the annotation's, red first by assertion; the docstring and the README sentence say what the code does (Go: a file's owner; Swift and the JVM: a directory no annotation can claim).
    **Workaround:** do not annotate a Go file away from its package's node.
    **Bead:** `beadloom-4epc` (filed by the coordinator on 2026-10-24 from the third `law7` run, fix (a) under the owner's no-half-measures directive; S4, before the fourth run, which depends on it)
    **measured_on:** 2026-10-24 9.0.0 (the S4 code at `60a1f566`)

384. [2026-10-24] [MEDIUM] the portal's Doctor card reads PASS over a check doctor did not run, and the separator check drops earlier tables' findings when a later one cannot be read

    **Severity:** medium (a surface that states a population doctor did not measure — the card says `PASS`, `0 errors, 0 warnings` while `doctor_summary` on the same index says one check was not run; the ruled rule of #316/#374 is that a verdict names what it did not run)
    **Command:** `beadloom site` (or the dashboard data file) on the monorepo fixture with a `code_imports` table lacking `file_path`
    **Context:** found 2026-10-24 by `beadloom-law7` (third run) over `60a1f566`; both halves follow `beadloom-mgux`'s `Severity.NOT_RUN` and `beadloom-vvxy`'s separator change — neither account named the portal.
    **Issue:** `application/site/dashboard/gate_metrics.py` (:109–:125) and `status_cards.py` (:78–:88) ignore `NOT_RUN`: `doctor_summary` reads `9 check(s) clean; 1 check(s) not run (index_separator)` while the card reads `ok`, `PASS`, `0 errors, 0 warnings`. `application/doctor.py` :354 (at `5129ab73`): the separator check drops the backslash findings already gathered for earlier tables when a later table cannot be read (vvxy's judgement call d, no reason given).
    **Expected:** the card carries the not-run count and names and is not `PASS` when a check was not run (the Gate's word, `not run` beside the verdict, as `beadloom ci` prints it); `by_severity` carries `not_run`; the separator check keeps the findings found and adds the `NOT_RUN` row for the table not read, both named in the closing clause; red first by assertion.
    **Workaround:** read `beadloom doctor`'s closing line, not the card.
    **Bead:** `beadloom-zw6d` (filed by the coordinator on 2026-10-24 from the third `law7` run; S4, before the fourth run, which depends on it)
    **measured_on:** 2026-10-24 9.0.0 (the S4 code at `60a1f566`)

385. [2026-10-24] [LOW] a verdict-room scenario asserts the room lacks the `search` extra, so an all-extras room fails it and seven suites with it

    **Severity:** low (a test's false red, no product verdict; it hides in the project's own rooms, which do not install every extra, and shows in a reviewer's `--all-extras` clone)
    **Command:** `uv sync --frozen --all-extras` then `uv run pytest tests/acceptance/application/verdict-room/`
    **Context:** found 2026-10-24 by `beadloom-law7` (third run) in a fresh clone of `60a1f566`; it fails the same way at `4d7ce453`, so it predates S4.
    **Issue:** `tests/acceptance/application/verdict-room/room_extras.feature:31` assumes the room lacks the `search` extra; a room that has it fails the scenario, and 7 further suites that re-run or judge it fail with it (8 failed of 15647).
    **Expected:** a scenario reads the room it runs in and asserts about that room, or builds its own; red first by assertion in an all-extras environment.
    **Workaround:** install the project's declared extras set, not `--all-extras`.
    **Bead:** `beadloom-nmoy` (filed by the coordinator on 2026-10-24 from the third `law7` run's measurements; deferred to S5)
    **measured_on:** 2026-10-24 9.0.0 (the S4 code at `60a1f566`)

382. [2026-10-24] [LOW] `doctor` raises over a locked index before its first row, and the source-coverage check judges a root other than the one it is given

    **Severity:** low (a raise is not a false green: the CLI exits 1 with a traceback and no row, so the Gate's `doctor` leg is honest if unreadable over a lock; the root mismatch changes which files are judged only for a caller that passes a root other than the index's own)
    **Command:** `beadloom doctor` over an index another process holds locked
    **Context:** found 2026-10-24 on the S4 code (`features/BDL-083` at `5129ab73`) by `beadloom-vvxy` while bringing the source-coverage and separator checks to the one vocabulary over a lock (entry 380); after `mgux` and `vvxy` every check that guards an index read answers a lock with a `[not run]` row.
    **Issue:** the first four checks of `run_checks` (`_check_empty_summaries` first) guard no read, so over a really locked index the run raises `OperationalError` at the first of them and no check's row is printed — the one vocabulary holds per check, not for the run. `_check_source_coverage` reads the project root from `PRAGMA database_list` and ignores the `project_root` argument `run_checks` receives. Added from the third `law7` run: with `sync_state` dropped and nodes present, source coverage answers `All source files are tracked.` — the missing-table reading covers the whole check (vvxy's hand-off), a precedent to judge when the lock vocabulary is finished. Added 2026-10-24 from the `2w8u` hand-back: two more unguarded reads of the same shape — `_check_file_owner`'s index read (over `code_symbols` without the `annotations` column `doctor` exits 1 with a traceback from `FileOwnership.read`, measured through the CLI; the SPEC's 'four checks' sentence left it out and was corrected by `2w8u`) and `_check_symbol_drift`'s per-pair read of `code_symbols` after its guarded `sync_state` query, so an error in the middle of the run raises.
    **Expected:** a lock met by any check reads as that check not run, named in the closing clause, exit 0 when nothing that ran found an error; source coverage judges the root it is given; reproduced red first with `tests/support/locked_index.py`; the pin's count follows.
    **Workaround:** close the other process's hold on the index before `doctor`.
    **Bead:** `beadloom-sx7i` (filed by the coordinator on 2026-10-24 from the hand-back of `beadloom-vvxy`; deferred to S5 beside entries 379 and 381)
    **measured_on:** 2026-10-24 9.0.0 (the S4 code at `5129ab73`)

380. [2026-10-23] [MEDIUM] `doctor`'s source-coverage check answers OK over a locked index through two catch-all handlers, and the separator check raises where the two narrowed checks say not run

    **Severity:** medium (a `[ok]` row for a check that did not run — the class the S4R re-run named for `doctor`'s symbol-drift and stale-sync checks and `beadloom-mgux` closed for those two; the same code keeps two more, and one of them is reached over a locked `sync_state`, so the Gate's `doctor` leg can print OK over an index it could not read)
    **Command:** `beadloom doctor` over an index another process holds locked
    **Context:** found 2026-10-23 on the S4 code (`features/BDL-083` at `4db202e8`) by `beadloom-mgux` while narrowing the two handlers its bead named; the pin of `beadloom-vc0c` judges handlers that name `OperationalError` and, since `mgux`, leaves catch-all handlers outside with a stated reason — these two are therefore invisible to it.
    **Issue:** `application/doctor.py` `_check_source_coverage` keeps two `except Exception` handlers that answer OK: one around `PRAGMA database_list` ("Could not determine project root — skipping"), one around `check_source_coverage` ("Source coverage check failed — skipping."); `mgux`'s probe reached the second over a locked `sync_state`. The separator check of `beadloom-vc0c` raises on a lock, while the two narrowed checks report `Severity.NOT_RUN` — two answers to one condition in one command.
    **Expected:** by the ruled rule of `vc0c`/`mgux`: a handler around an index read reads only the missing table as the empty index; any other `sqlite3.OperationalError` becomes a `NOT_RUN` row that names the error, left out of N and named in `doctor_summary`'s closing clause; the separator check answers the same way; red first by assertion with `tests/support/locked_index.py`; the pin's count follows and its docstring still says why catch-all handlers are outside it.
    **Workaround:** close the other process's hold on the index before `doctor`.
    **Bead:** `beadloom-vvxy` (filed by the coordinator on 2026-10-23 from the hand-back of `beadloom-mgux`; S4, before the third `law7` run, which depends on it)
    **measured_on:** 2026-10-23 9.0.0 (the S4 code at `4db202e8`)

381. [2026-10-23] [LOW] `has_fts5` answers False over a locked index, so search takes the no-FTS5 path where the index was only unreadable

    **Severity:** low (no Gate verdict reads falsely; search is interactive, and the same probe answers correctly once the lock is gone — the cost is a wrong engine for one call and no word about why)
    **Command:** `beadloom search "<query>"` over an index another process holds locked
    **Context:** found 2026-10-23 on the S4 code (`features/BDL-083` at `4db202e8`) by `beadloom-mgux` while narrowing `doctor`'s handlers; `has_fts5` is outside that bead and outside the pin of `beadloom-vc0c`.
    **Issue:** `context_oracle/search.py` `has_fts5` returns False on any error of its probe, a lock included, so a caller over a locked index reports (or silently uses) a search engine that is not the one the index has.
    **Expected:** the probe reads only a missing FTS5 module (or the missing table) as 'no FTS5' and otherwise names the index it could not read; reproduced red first with `tests/support/locked_index.py`; the pin's reach over `has_fts5` stated.
    **Workaround:** close the other process's hold on the index before `search`.
    **Bead:** `beadloom-xn6k` (filed by the coordinator on 2026-10-23 from the hand-back of `beadloom-mgux`; deferred to S5 beside entry 379, no Gate verdict reads falsely)
    **measured_on:** 2026-10-23 9.0.0 (the S4 code at `4db202e8`)

379. [2026-10-22] [LOW] `status` skips a node's context size on any database error, the TUI pays 5 s per surface over a locked index, and the app cannot open over one

    **Severity:** low (after entry 378's neighbour `beadloom-8rc9` the TUI panel says what it could not read; what remains is a short total in `status` with no word, and time: 5 s per surface call over a lock, and a dashboard that cannot mount over a locked index)
    **Command:** `beadloom status` and `beadloom tui` over an index another process holds locked
    **Context:** found 2026-10-22 on the S4 code (`features/BDL-083` at `18825fbc`) by `beadloom-8rc9` while making the TUI's sync panel show a lock as not read.
    **Issue:** `application/status.py` catches `(LookupError, sqlite3.Error)` and continues, a superclass handler outside the pin of `beadloom-vc0c`; `SyncDataProvider.get_sync_results` re-runs the check whenever its results are empty, so a lock costs the 5-second timeout per call; `BeadloomApp._open_db` runs `PRAGMA journal_mode=WAL` and fails at mount over a locked index after 5.4 s.
    **Expected:** `status` reads only the missing table as empty and otherwise names the node it could not read in its population line; the TUI asks once per refresh and keeps the answer; the app opens over a locked index in read mode and shows the lock as the panel does; the pin widens to superclass handlers that reach `OperationalError`; reproduced red first with `tests/support/locked_index.py`.
    **Workaround:** close the other process's hold on the index before `status` or `tui`.
    **Bead:** `beadloom-j8cx` (filed by the coordinator on 2026-10-22 from the hand-back of `beadloom-8rc9`; deferred to S5, no false verdict remains)
    **measured_on:** 2026-10-22 9.0.0 (the S4 code at `18825fbc`)

378. [2026-10-22] [LOW] a full reindex spends most of its time mapping git activity and mirroring test paths

    **Severity:** low (no verdict is wrong; the cost lands on the pre-commit hook and the Gate: a full reindex of this repository takes about 13 s, of which git activity's file-to-node map about 5.7 s with 514k `NodeSource` constructions and the test mirror resolution about 6.7 s)
    **Command:** `beadloom reindex --full` under `cProfile`
    **Context:** found 2026-10-22 on the S4 code (`features/BDL-083` at `7a8fa8ea`) by `beadloom-swov` (entry 342) after it brought the ownership lookups from 2.83 s to 0.73 s; measured on Darwin arm64 with a load average of about 6.
    **Issue:** `git_activity._map_file_to_node` rebuilds the node-source table per file, and `test_binding.mirror_resolution` resolves the mirror roots per file.
    **Expected:** each step reads its inputs once per run; a full reindex of this repository measured three times before and after with the load average stated; edges, pairs, test bindings and git activity byte-identical before and after.
    **Workaround:** none needed; the incremental reindex is unaffected.
    **Bead:** `beadloom-idzq` (filed by the coordinator on 2026-10-22 from the hand-back of entry 342; deferred to S5, not the false-stale family)
    **measured_on:** 2026-10-22 9.0.0 (the S4 code at `7a8fa8ea`)

377. [2026-10-21] [MEDIUM] `beadloom watch` watches four fixed folders, so on a monorepo it watches no code folder; two watcher filters and a second language mapping beside it

    **Severity:** medium (on a project whose code lives under `frontend/` and `backend/`, the first client's shape, `beadloom watch` and the TUI's watcher never see a code edit and reindex nothing; the docs-audit language fact counts languages the index does not read and misses `.mjs`, `.cjs`, `.vue`, `.kts`, `.mm`)
    **Command:** `beadloom watch` on the monorepo fixture, then an edit under `frontend/`
    **Context:** found 2026-10-21 on the S4 code (`features/BDL-083` at `a5a81ed8`) by `beadloom-gzla` (entry 376) while making every reader take the index's extension list.
    **Issue:** `application/watcher._get_watch_paths` watches `docs`, `src`, `lib` and `app` rather than the project's `scan_paths`; `_filter_relevant` and `tui/file_watcher._filter_paths` are two copies of one filter; `doc_sync/audit._EXT_TO_LANGUAGE` disagrees with `reindex/unread_code.LANGUAGE_OF`.
    **Expected:** the watchers watch the scan paths the index reads, docs paths included, and name them in their first line (N path(s) watched); one filter serves both; the audit's language fact reads the index's one mapping; reproduced red first on the monorepo fixture (the watched paths name `frontend/` and `backend/`, a `.ts` edit under `frontend/` triggers a reindex) and on a tree with `.mjs` and `.vue` (the audit's count equals the index's).
    **Workaround:** run `beadloom reindex` by hand after an edit outside `src/`.
    **Bead:** `beadloom-ywff` (filed by the coordinator on 2026-10-21 from the hand-back of entry 376; S4, before the S4R re-run)
    **measured_on:** 2026-10-21 9.0.0 (the S4 code at `a5a81ed8`)

376. [2026-10-21] [MEDIUM] four lists say which files are code, and the onboarding scanner's differs from the index's

    **Severity:** medium (`init` scans a different set of files than the index reads: the scanner's list has `.rb` and lacks `.mjs`, `.cjs`, `.kts`, `.swift` and the C family, so a bootstrapped graph can name files the index never pairs and miss files it does; the two watchers keep lists of their own, and the reindex walk is a second walk with the same list)
    **Command:** `beadloom init --bootstrap` on a project with a `.mjs` or `.swift` file, then `beadloom reindex` and `sync-check`
    **Context:** found 2026-10-21 on the S4 code (`features/BDL-083` at `ec45810c`) by `beadloom-m9b6` (entry 375) while making the untracked check read the index's own list (`infrastructure/scan_paths.CODE_EXTENSIONS`, 20 extensions, and `scan_code_files`).
    **Issue:** `onboarding/scanner/constants.py` keeps a second `_CODE_EXTENSIONS`, `tui/file_watcher.py` and `application/watcher.py` each a `_WATCH_EXTENSIONS`, and `reindex/indexing._index_code_files` walks the tree itself rather than through `scan_code_files`.
    **Expected:** one list and one walk, read by every reader; the scanner changes to the index's set and the change in what `init` scans is measured and stated on this repository and on the monorepo fixture; a test pins every module to the one list, red while any copy exists.
    **Workaround:** none; a file of an extension the scanner skips is added to the graph by hand.
    **Bead:** `beadloom-gzla` (filed by the coordinator on 2026-10-21 from the hand-back of entry 375; S4, before the S4R re-run)
    **measured_on:** 2026-10-21 9.0.0 (the S4 code at `ec45810c`)

375. [2026-10-21] [HIGH] `sync-check` reports no untracked file for a committed source file that is not a `*.py` directly in the node's directory

    **Severity:** high (a committed `.ts` file under a node's source, or a `.py` file in a subdirectory, reads rc 0 with no `untracked_files` row until a reindex, and the population line counts the rows without it; the first client's monorepo is TypeScript, so it is a false fresh on the project class the tool is adopted on; the Gate reindexes first, a plain `sync-check` does not)
    **Command:** `git add <node-source>/new.ts && git commit`, then `beadloom sync-check` with no reindex
    **Context:** found 2026-10-21 by S4T (`beadloom-7hlj`) on `68e8aa8d` and on the S4 code at `0f504a9b` alike, so it predates S4 and is no regression; seen while re-running entry 348's Command, whose own case was frontend files.
    **Issue:** `check_source_coverage` (`doc_sync/engine.py`) lists `*.py` files directly in a node's source directory and nothing else, so the untracked check never sees a file of another language or at a deeper level; `reindex --full` then shows one row more.
    **Expected:** the check reads every file the index would read, every configured language's extensions, at any depth under the node's source, the owner rule of entry 347 deciding whose file it is and the test rules of entries 349 and 366 excluding tests; its details and population line state what it read (N file(s) under the source, M extension(s)); reproduced red first on the monorepo fixture with a committed `.ts` under a frontend node and a `.py` in a subdirectory of a backend node, both reported with rc 2 before and after `reindex --full`; the rule is agreed with the owner before code.
    **Workaround:** run `beadloom reindex` before `sync-check`, as the Gate does.
    **Bead:** `beadloom-m9b6` (filed by the coordinator on 2026-10-21 from the S4T hand-back; S4, P1, after S4T, reviewed by `beadloom-pbi2` before S4W; code waits for the owner's ruling)
    **measured_on:** 2026-10-21 9.0.0 (`68e8aa8d` and the S4 code at `0f504a9b`)

374. [2026-10-21] [HIGH] no verdict names the beadloom that produced it, so a released binary ahead of the tree's on PATH measures the tree with another instrument and nothing says so

    **Severity:** high (the S1 family, a gate that lies: a `uv tool install` of the released 9.0.0 at 10:00 put `~/.local/bin/beadloom` ahead of `.venv/bin` on PATH, and from then on every plain `beadloom` call in this checkout ran the released code against the branch's tree and index; the coordinator's `landing-check` answered `No such command`, a bead's first attestations re-ran the defect it was fixing, and two of the three observations behind entry 372 had most likely run the same way)
    **Command:** `beadloom sync-check`, `beadloom ci`, `beadloom sync-update`, `beadloom landing-check`, every command with a verdict
    **Context:** found 2026-10-21 on the S4 code (`features/BDL-083` at `5ebe55f6`) by `beadloom-e8ds` (entry 372), which noticed that the README's pairs with `scope_check.py` and `axes_section.py` read ok again after its own narrowed attestation, and traced it to the binary on PATH; the symlink `~/.local/bin/beadloom` is dated 2026-10-21 10:00.
    **Issue:** a verdict reads the same whichever beadloom computed it; the version is printed by `--version` only, and no command compares the running beadloom with the one the project's own environment resolves.
    **Expected:** every command that prints a verdict or a population line names its instrument in that line, `beadloom <version> from <import path>`, in the plain output, the JSON (an `instrument` key), the hook line and the Gate summary alike; and when the project's own environment (`.venv/bin/beadloom`, or the beadloom its lockfile pins) resolves a different beadloom than the running one, the command prints one line saying so before the verdict, exit code unchanged (whether the Gate blocks on it is the owner's call); reproduced red first by assertion on a verdict line with no instrument and on a fake project environment whose beadloom differs from the running one.
    **Workaround:** call `.venv/bin/beadloom` (or `uv run beadloom`) by path in this checkout; `uv tool uninstall beadloom` removes the shadow.
    **Bead:** `beadloom-ub74` (filed by the coordinator on 2026-10-21 from the hand-back of entry 372; S4, P1, before S4T)
    **measured_on:** 2026-10-21 9.0.0 (the released binary against the S4 code at `5ebe55f6`)

373. [2026-10-21] [HIGH] an incremental reindex after a committed code edit reads the pair `ok` when no `sync-check` ran before the edit

    **Severity:** high (a false `ok` is the verdict a push meets and nothing clears it, the opposite half of the false-stale family; observed once, so the bead's first step is the red reproduction)
    **Command:** `beadloom reindex --full`, an edit to a paired code file, `git commit`, `beadloom reindex`, `beadloom sync-check`
    **Context:** observed 2026-10-21 on the S4 code (`features/BDL-083` at `291fdd66`) by `beadloom-ba9w.30` (entry 366) while writing its scenario on the monorepo fixture; the scenario now records a `sync-check` verdict before the edit, and with that first run the same sequence reads the pair `stale (hash_changed)`.
    **Issue:** without a check between the full reindex and the edit, the first `sync-check` after the incremental reindex printed the edited pair `ok`: the edited hash is recorded as the baseline before any judgement is made over the edit.
    **Expected:** the first `sync-check` over a tree judges an edit made since the index was built exactly as a second run would, so a pair whose code changed since the last recorded state reads stale whether or not a check ever ran before; reproduced red first on the fixture with and without the first check, with committed and uncommitted edits, and the recording step named (the incremental reindex's `sync_state` step of entry 348 or the two-phase record of entry 361).
    **Workaround:** run `sync-check` once right after `reindex --full`, before any edit.
    **Bead:** `beadloom-gri6` (filed by the coordinator on 2026-10-21 from the hand-back of entry 366; S4, after `beadloom-ba9w.30`, before S4T)
    **measured_on:** 2026-10-21 9.0.0 (the S4 code at `291fdd66`)

372. [2026-10-21] [MEDIUM] `sync-update --pair <doc> --code <file>` narrowed to one pair also marks the document's other pairs ok

    **Severity:** medium (an attestation is a human's word that a document describes a code file; one that silently covers pairs nobody looked at turns a stale verdict green without anybody having said so, and the command prints no population to show it)
    **Command:** `beadloom sync-update --pair <document> --code <file>`
    **Context:** observed twice on 2026-10-21 on the S4 code by beads that never touched each other's files: `beadloom-ba9w.31` at `c20ef172` narrowed an attestation to one application pair and found four site-generation SPEC pairs marked ok in the local index, code files it had not touched; `beadloom-su66` at `6218a4ef` attested `domains/doc-sync/README.md` against `engine.py` and found the README's pairs with `scope_check.py` and `axes_section.py` turned from `symbols_changed` to ok, while the scope-check SPEC's pair with `scope_check.py` stayed stale.
    **Issue:** the narrowing by `--code` holds for the document named and not for the pairs it attests: every pair of the document reads ok after the command, and the output names only the pair the caller asked for.
    **Expected:** the command attests exactly the pair it names, never another pair of the same document or code file, and its output states the population — how many pairs it attested and how many of the document's pairs it left as they were, zero included; reproduced red first on the monorepo fixture with one document paired with two stale code files.
    **Workaround:** re-run `sync-check` after every narrowed attestation and read the pairs that moved.
    **Bead:** `beadloom-e8ds` (filed by the coordinator on 2026-10-21 from the hand-backs of entries 338 and 347; S4, before S4T; landed `4715d07e`: the cause was `attest_ref` handing the node's symbol surface to every pair it did not attest and the rebuild giving every pair of a node one hash; the bead also found that two of the three observations above had most likely run through the released 9.0.0 on PATH (entry 374), so the mechanism reproduced red on the fixture is the evidence that stands)
    **measured_on:** 2026-10-21 9.0.0 (the S4 code at `c20ef172` and `6218a4ef`)

371. [2026-10-21] [MEDIUM] the TUI shows an edge only tests import through as a code edge, after every other reader learned to show it apart

    **Severity:** medium (the ruling on entry 338 says every reader shows a test edge apart from a code edge; a reader that does not is the half-measure the ruling refused, and the TUI is the reader an operator opens first)
    **Command:** `beadloom tui` on the monorepo fixture after `reindex --full`
    **Context:** found 2026-10-21 on the S4 code (`features/BDL-083` at `c20ef172`) by the hand-back of `beadloom-ba9w.31`, which gave `ctx`, `why` (tree, panel, JSON and the MCP tool), the Mermaid graph, C4, `docs polish`, the portal's node pages and the viewer a `from_tests` mark, heading or legend entry each.
    **Issue:** the TUI's graph tree lists the fixture's edge `app-styles -> entities-metric` as a plain `depends_on`, the one reader left where a test edge and a code edge read the same.
    **Expected:** the TUI marks a test edge the way `why` does (`depends_on, from tests`) under a group of its own, prints its count wherever the TUI prints populations, and reads byte-identical apart from that count when there are none.
    **Workaround:** `beadloom why <node>` names the test edges under their own heading.
    **Bead:** `beadloom-1mpi` (filed by the coordinator on 2026-10-21 from the hand-back of entry 338's third clause; S4, before S4T; the rule is entry 338's ruling, already recorded)
    **measured_on:** 2026-10-21 9.0.0 (the S4 code at `c20ef172`)

370. [2026-10-21] [HIGH] a CRLF code file reads `stale (hash_changed)` on every run of a freshly indexed, committed tree

    **Severity:** high (a checkout with `core.autocrlf` reads every code file stale on every run and `sync-check` never returns rc 0 there; it is the Windows class that entry 353 left unmeasured, and no re-attestation clears it)
    **Command:** `beadloom reindex --full`, `beadloom sync-check`
    **Context:** found 2026-10-21 on the S4 code (`features/BDL-083` at `79796fd6`) by `beadloom-zl7e` (entry 361) while measuring idempotence on the monorepo fixture: `sections.py` converted to CRLF, `reindex --full`, then `sync-check` twice.
    **Issue:** both runs print the pair `stale (hash_changed)` and exit 2 with nothing changed between the reindex and the checks. The index stores the sha256 of the file's bytes (`application/reindex/change_detection._compute_file_hash`), and the freshness check hashes the text `read_text()` returns after newline translation (`doc_sync/engine._file_hash`); the two hashes of one unchanged CRLF file never agree.
    **Expected:** both readers hash the same content, reached from one function, so a freshly indexed tree reads `ok` whatever its line endings; the rule for which content — the bytes as stored, so that a line-ending conversion is a content change as it is for git, or the newline-normalised text on both sides, so that a conversion never stales a pair — is agreed with the owner before code (the coordinator recommends the bytes).
    **Workaround:** `git config core.autocrlf false` and a fresh checkout.
    **Bead:** `beadloom-tvap` (filed by the coordinator on 2026-10-21 from the hand-off of entry 361; S4, after `beadloom-rq15` since both edit `engine.py`; code waits for the owner's ruling)
    **measured_on:** 2026-10-21 9.0.0 (the S4 code at `79796fd6`)

369. [2026-10-21] [LOW] a ruled-out scope-check finding repeats the axis names once per table that rules the node out

    **Severity:** low (the finding is right and reads as if four axes ruled where two did)
    **Command:** `beadloom scope-check --base origin/main`
    **Context:** found 2026-10-21 on the S4 code (`features/BDL-083` at `33a7a183`) by the hand-back of entry 316 (`beadloom-zuby`), present before that entry's change: a node ruled out by rows of several axes tables of one RFC.
    **Issue:** on `src/beadloom/doc_sync/axes_section.py`, ruled out by four rows of two S1 tables of BDL-083's RFC, the finding reads `which the axis callers, branches, callers, branches names and rules out of scope`: one name per row, none deduplicated.
    **Expected:** each axis named once in the order first met, and the number of tables that ruled the node out beside them.
    **Workaround:** none needed; the verdict is unchanged.
    **Bead:** `beadloom-jbbi` (filed by the coordinator on 2026-10-21 from the hand-back of entry 316; S4, beside `beadloom-rq15` by the wave plan)
    **measured_on:** 2026-10-21 9.0.0 (the S4 code at `33a7a183`)

368. [2026-10-21] [LOW] `waves` prints the declared axes' seed as one string joining every derivation block

    **Severity:** low (one line of 2479 characters on BDL-083's RFC; the facts are right and nobody can read them)
    **Command:** `beadloom waves <bead-id> ...`
    **Context:** found 2026-10-21 on the S4 code (`features/BDL-083` at `33a7a183`) by the hand-back of entry 316 (`beadloom-zuby`): the section reader now carries one seed and one unresolved count per `###` heading, and the plan's `Declared axes` block prints their union.
    **Issue:** on BDL-083's RFC (16 derivation blocks at the time) the `seed:` line joins 16 Seed fields into one line of 2479 characters with nothing naming the block each came from, and the `the derivation could not reach:` line joins the 16 Unresolved fields the same way.
    **Expected:** one line per derivation block for the seed and for what the derivation could not reach, each naming its heading, and the number of blocks read beside them; a flat section prints as today.
    **Workaround:** read the RFC's `## Axes` section itself.
    **Bead:** `beadloom-ovc9` (filed by the coordinator on 2026-10-21 from the hand-back of entry 316; S4, after `beadloom-rq15` by the wave plan)
    **measured_on:** 2026-10-21 9.0.0 (the S4 code at `33a7a183`)

367. [2026-10-21] [MEDIUM] a table under a `## Axes` subsection is placed by nothing, so decision-reason judges none of the rows the scope-check now reads

    **Severity:** medium (the same reader class as entry 316: the scope-check reads the 884 rows of BDL-083's RFC and the Gate is judged by them, while the writing-standard check over a decision's reason sees none of those rows; the report says `judged by nothing` in a line nobody acts on)
    **Command:** `beadloom docs quality`
    **Context:** found 2026-10-21 on the S4 code (`features/BDL-083` at `33a7a183`) by the hand-back of entry 316 (`beadloom-zuby`): a table is placed by its own section's title against the declared decision sections (`architectural decisions`, `axes`, `non-behavioural declaration`), and a `###` subsection's title under `## Axes` is a target path.
    **Issue:** the 16 subsection tables of BDL-083's RFC and the 6 of BDL-082's read NOT CLASSIFIED before and after entry 316 (58 tables and 58), while the flat table under `## Axes` is judged as an axes table; the same rows one heading deeper are judged by nothing.
    **Expected:** a table under a subsection is placed by the nearest enclosing heading that places against the declared sections, so a subsection table under `## Axes` is an axes table for every reader; decision-reason judges its Why cells as it judges the flat table's, and the NOT CLASSIFIED population drops by exactly those tables. This changes a user-visible verdict, so the rule is agreed with the owner before code.
    **Workaround:** none; the NOT CLASSIFIED line is informational.
    **Bead:** `beadloom-awx4` (filed by the coordinator on 2026-10-21 from the hand-back of entry 316; S4, code waits for the owner's ruling on the Expected)
    **measured_on:** 2026-10-21 9.0.0 (the S4 code at `33a7a183`)

366. [2026-10-20] [MEDIUM] a file under a declared test root is honoured as a test for binding and read as code for freshness when the root lies inside the sources, so the site scaffold's e2e specs pair with the site's document; and a node whose only files are tests would read a false reason

    **Severity:** medium (the project's own repository carries a false-stale source: a browser-test edit marks `services/vitepress-site.md` stale, and the fix of the 13 red layout assertions edits exactly those files)
    **Command:** `beadloom reindex`, `beadloom sync-check`, `beadloom sync-update --pair`
    **Context:** found 2026-10-20 on the S4 code (`features/BDL-083` at `49f6cac2`) in the hand-back of entry 349 (`beadloom-fvi6`): `config.yml` declares `src/beadloom/site_scaffold/e2e` a test root, and the 33 Playwright specs there (54 files with their helpers) form pairs with `services/vitepress-site.md` because the 349 rule reached tests outside every recorded root and left a root declared inside a source as a guard that passes by design.
    **Issue:** the test-root declaration is honoured for binding and ignored for freshness: an edit of a spec under the declared root reads `[stale] vitepress-site ... (hash_changed)` although the document describes the viewer, not its tests. A second gap named by the same hand-back: a node whose only files are tests reads the reason `files_owned_by_nested_nodes`, which is false; not measured on any project.
    **Expected:** a file under a declared test root is a test wherever the root lies: it pairs with no document and is no untracked file of its node, the test binding still holds it; on this repository the declared surface goes 847 to 814 with the non-blocking SHRANK notice and `sync-check` stays rc 0; a node whose only files are tests reads a reason of its own or no row.
    **Workaround:** re-attest the site's document after every spec edit with `sync-update vitepress-site --yes`.
    **Bead:** `beadloom-ba9w.30` (filed by the coordinator on 2026-10-20; the rule ruled by the owner the same day, wave 8 of S4 after `beadloom-su66`)
    **measured_on:** 2026-10-20 9.0.0 (the S4 code at `49f6cac2`)

365. [2026-10-20] [MEDIUM] a contract's unknown key (`body_from`) is indexed and exported without a word, so a producer that points at an AsyncAPI document federates `CONFIRMED` over a body nobody read

    **Severity:** medium (an unknown key is the shape a planned feature's syntax takes before the feature exists, and accepting it silently turns a payload the author meant to declare into no payload at all; the federation verdict then reads green)
    **Command:** `beadloom reindex`, `beadloom export`, `beadloom federate --fail-on default <producer> <consumer>`
    **Context:** found 2026-10-20 on 9.0.0 (the code of `main` at `41245dc7`) by BDL-083 S3e (`beadloom-8pzg`) while measuring #160: a throwaway producer satellite declared an AMQP contract with `body_from: asyncapi.yaml` beside an AsyncAPI 2.6 document; a throwaway consumer declared a conflicting body inline.
    **Issue:** `reindex` exited 0 with no warning, `export` carried `"body_from": "asyncapi.yaml"` verbatim and no `body`, and `federate` reported `CONFIRMED: 1` (exit 0), while the same payload declared inline as `body:` on the producer made the pair `BREAKING` (exit 1). The contract loader accepts keys it does not read.
    **Expected:** an unknown contract key is a finding that names the key, the node and the keys the loader accepts, at `reindex` and in the Gate.
    **Workaround:** declare the payload inline as `body:`.
    **Bead:** `beadloom-xvjf` (found and filed on 2026-10-20 from BDL-083 S3e, `beadloom-8pzg`)
    **measured_on:** 2026-10-20 9.0.0

364. [2026-10-20] [LOW] `init --mode import` names the domains it imports after the document file (`readme`, `readme-domain`) instead of the directory the document describes

    **Severity:** low (the graph is usable and the names are wrong; every later reference, `refs:` line and SPEC path carries them)
    **Command:** `beadloom init --yes --mode import`
    **Context:** found 2026-10-20 on 9.0.0 (the code of `main` at `41245dc7`) by BDL-083 S3d (`beadloom-d9te`) while measuring #217, on a throwaway project with `src/{auth,billing}` and `docs/domains/{auth,billing}/README.md`.
    **Issue:** the run printed `Imported: 2 documents` and wrote the two domains as the nodes `readme` and `readme-domain`: the node id comes from the document's file stem, and two documents both named `README.md` are told apart by a suffix.
    **Expected:** an imported domain takes its id from the directory its document describes (`auth`, `billing`), and two candidates for one id are reported rather than suffixed.
    **Workaround:** rename the nodes in `.beadloom/_graph/imported.yml` by hand.
    **Bead:** `beadloom-ix7o` (found and filed on 2026-10-20 from BDL-083 S3d, `beadloom-d9te`)
    **measured_on:** 2026-10-20 9.0.0

363. [2026-10-20] [MEDIUM] `init --bootstrap` exits 0 while it prints that `ci` will fail its lint step on the graph it leaves

    **Severity:** medium (a script or an agent that reads the exit code takes a bootstrap whose own report says the Gate will be red as a success; the sentence is honest and the code is not)
    **Command:** `beadloom init --yes --mode import`, then `beadloom init --bootstrap`
    **Context:** found 2026-10-20 on 9.0.0 (the code of `main` at `41245dc7`) by BDL-083 S3d (`beadloom-d9te`) while measuring #217, on a throwaway project with two imported domain documents.
    **Issue:** the bootstrap printed `the graph already in .beadloom/_graph/ does not pass the rules this command wrote alongside it`, named both `domain-needs-parent` errors and `` `beadloom ci` will fail its lint step: 2 error(s), 0 warning(s) ``, and exited 0.
    **Expected:** the exit code agrees with the report: non-zero when the graph the command leaves fails the rules it wrote, or the exit 0 is a stated decision in the output and the onboarding SPEC. #217 holds the separate question of who parents the orphans.
    **Workaround:** read the output, not the exit code.
    **Bead:** `beadloom-dw74` (found and filed on 2026-10-20 from BDL-083 S3d, `beadloom-d9te`)
    **measured_on:** 2026-10-20 9.0.0

362. [2026-10-20] [MEDIUM] `doctor` reports no stale sync entry while `sync-check` on the same tree reports two stale pairs

    **Severity:** medium (two surfaces of one tool answer one question in opposite ways, and the reader cannot tell which population either counted)
    **Command:** `beadloom doctor`, `beadloom sync-check`
    **Context:** found 2026-10-20 on 9.0.0 (the code of `main` at `41245dc7`) by BDL-083 S3b (`beadloom-wvcc`) on one state of the monorepo fixture.
    **Issue:** `doctor` printed `[ok] No stale sync entries.` while `sync-check` printed two `untracked_files` pairs stale (rc 2): `doctor` reads the stored status, `sync-check` computes the reasons, and both call their population "stale".
    **Expected:** each surface names the population it counts, as `beadloom-r9t5` decides for the four populations called "stale docs"; a reason that only the computation knows is either reported by both or named as the difference.
    **Workaround:** trust `sync-check`, which the Gate runs.
    **Bead:** `beadloom-r9t5` (found and filed on 2026-10-20 from BDL-083 S3b, `beadloom-wvcc`)
    **measured_on:** 2026-10-20 9.0.0

361. [2026-10-20] [MEDIUM] `sync-check` is not idempotent after a code and document edit: the first run records the document edit and judges before it, so it reads a false stale that the second run clears

    **Severity:** medium (the Gate runs `sync-check` once, so the false stale is the verdict a push meets; the false-stale family of BDL-083 S4)
    **Command:** `beadloom reindex && beadloom sync-check && beadloom sync-check`
    **Context:** found 2026-10-20 on 9.0.0 (the code of `main` at `41245dc7`) by BDL-083 S3b (`beadloom-wvcc`) on the monorepo fixture: a code file and its node's document edited together, one `reindex`.
    **Issue:** the first `sync-check` printed two pairs `stale (hash_changed)`; the second, with nothing changed between them, printed them `ok`. The first run records the document edit (the two-phase block of `doc_sync/engine.py`) and judges before the record.
    **Expected:** one run judges after it records the document edit, so two consecutive runs over one tree give one answer.
    **Workaround:** run `sync-check` twice.
    **Bead:** `beadloom-zl7e` (found and filed on 2026-10-20 from BDL-083 S3b, `beadloom-wvcc`)
    **measured_on:** 2026-10-20 9.0.0

360. [2026-10-20] [MEDIUM] after the Gate's `reindex` step crashes, `sync-check` reads `PASS` over 0 pairs: a step whose input a crashed step did not produce reports a verdict over nothing

    **Severity:** medium (the run is red by the crash, so no push passes on it; the step line itself is a pass over an empty population, the class this project calls a gate that lies)
    **Command:** `beadloom ci` over a `.beadloom/config.yml` that cannot be read
    **Context:** found 2026-10-20 on 9.0.0 (the code of `main` at `41245dc7`) by BDL-083 S3a (`beadloom-k6f1`) while measuring #287, on three copies of the monorepo fixture: an unclosed flow sequence, a top level that is a list, a byte `0xe9`.
    **Issue:** in every shape the Gate printed `reindex ERROR: crashed` and then `::notice::sync-check PASS: 0 pair(s) fresh`; `ci` exited 1 because of the crash.
    **Expected:** a step that reads an index the `reindex` step failed to build reports `NOT CHECKED` naming the crashed step, and a pass over 0 pairs is never printed as `PASS`.
    **Workaround:** read the first `ERROR` line and ignore the steps after it.
    **Bead:** `beadloom-q2kh` (found and filed on 2026-10-20 from BDL-083 S3a, `beadloom-k6f1`)
    **measured_on:** 2026-10-20 9.0.0

359. [2026-10-20] [MEDIUM] `clean-room --at` inside a foreign git work tree builds the room without a warning, and its "carries no .git" line is false of what git sees there

    **Severity:** medium (a verdict taken in such a room is a verdict about the enclosing repository's git state; the six measure agents of BDL-083 S3 shared one scratchpad, and one room landed inside another agent's fixture)
    **Command:** `beadloom clean-room <bead-id> --at <a directory inside another repository's work tree> --carry ...`, then `beadloom ci` in the room
    **Context:** found 2026-10-20 on 9.0.0 (the code of `main` at `41245dc7`) by BDL-083 S3a (`beadloom-k6f1`): the session scratchpad held an older fixture repository at its top, and a room for #334 was built inside that work tree.
    **Issue:** the room was created without a word; `ci` in it read the nested-root refusal (`the git root is above the project root`), while the room's own report said `it carries no .git` — true of the room, false of what git resolves there. The command checks that it created the directory and not that no repository encloses it.
    **Expected:** `clean-room` refuses, or warns naming the enclosing work tree, when `--at` lies inside a git work tree, and the room's limits name what git resolves there.
    **Workaround:** build rooms under a directory that no repository encloses.
    **Bead:** `beadloom-q5sg` (found and filed on 2026-10-20 from BDL-083 S3a, `beadloom-k6f1`)
    **measured_on:** 2026-10-20 9.0.0

358. [2026-10-20] [MEDIUM] `ci`'s ownership block lists the merge-slot bead among the claimed beads while a neighbour holds the landing lock

    **Severity:** medium (the ownership report's population of claimed beads includes tracker state that is not work, so a reader counts one more claim than exists and sees a bead that can never own a finding)
    **Command:** `beadloom ci` (the ownership block) while another bead holds the merge slot
    **Context:** found 2026-10-20 on 9.0.0 (the code of `main` at `41245dc7`) by BDL-083 S3a (`beadloom-k6f1`) on this repository, while a neighbour of the wave held the landing lock.
    **Issue:** the block printed `beadloom-merge-slot owns no finding` among the claimed beads: the slot is kept by bd as a bead that is `in_progress` while held, and the ownership report takes every in-progress bead as a claim.
    **Expected:** the claimed-bead population excludes the merge-slot bead, or names it apart as the landing lock's record with its holder.
    **Workaround:** read the line as noise.
    **Bead:** `beadloom-of49` (found and filed on 2026-10-20 from BDL-083 S3a, `beadloom-k6f1`)
    **measured_on:** 2026-10-20 9.0.0

357. [2026-10-19] [HIGH] the hooks `install-hooks` writes never run on a repository `bd init` initialised: bd 1.0.4 sets `core.hooksPath=.beads/hooks` while `install-hooks` writes `.git/hooks`, so the pre-commit checks and the pre-push Gate are silent there and a push goes through with the hook installed

    **Severity:** high (every check the hooks carry — lint over staged paths, sync-check, the ACTIVE/tracker coherence, the landing-lock check, the pre-push Gate — is silent on the layout `bd init` produces, and nothing says so; the #326 class, a gate that does not fire)
    **Command:** `beadloom install-hooks`, `git push`, `beadloom doctor`
    **Context:** measured 2026-10-19 on a copy of the monorepo fixture with bd 1.0.4 while measuring #354 (S2g, `beadloom-89gm`): `bd init` had set `core.hooksPath=.beads/hooks`; `install-hooks` reported success and wrote `.git/hooks/pre-commit` and `.git/hooks/pre-push`; a push that the new landing check must refuse went through, because git ran the hooks under `.beads/hooks` and nothing there. This repository is safe only because it sets `core.hooksPath` back to `.git/hooks` by hand, a fact recorded nowhere a new clone reads.
    **Issue:** `install-hooks` writes where it assumes git looks instead of where git looks; `doctor` and `config-check` do not read `core.hooksPath`, so the installed-but-never-run state has no finding.
    **Expected:** `install-hooks` reads `core.hooksPath` and installs where git looks (chaining to an existing hook of bd's if one is there), or refuses by name with the setting and the two paths; `doctor` names a `core.hooksPath` that points away from the installed hooks; the pre-push liveness is measurable (a test over a repository whose `core.hooksPath` points elsewhere). Placed 2026-10-19 by the coordinator in BDL-083 as `beadloom-ba9w.23`, to be placed by S3's result.
    **Workaround:** `git config core.hooksPath .git/hooks` after `bd init`, or copy the hooks into `.beads/hooks`.
    **Bead:** `beadloom-ba9w.23` (re-measured live on 2026-10-20 by BDL-083 S3a, `beadloom-k6f1`)
    **measured_on:** 2026-10-20 9.0.0

356. [2026-10-19] [HIGH] `setup-agentic-flow --tool cursor` writes the five role files and a 17-line rules stub and no core, no project layer and no commands, so an agent on Cursor runs the flow with no DoD, no tracker discipline and no epic-closure duties; `setup-mcp` writes one machine's absolute path

    **Severity:** high (the adopter's second tool runs the composed flow with none of the rules the Gate's prose relies on; CI caught one formatting error, nothing caught the rest, and every finding below is one the flow was written to prevent)
    **Command:** `beadloom setup-agentic-flow` (manifest `flow-manifest.json`), `beadloom setup-mcp`, MCP `complete_bead`, `bd close`
    **Context:** measured 2026-10-19 on an anonymised adopter's monorepo (Python backend, Vue frontend, GitLab CI, trunk `master`) after a teammate on Cursor (Windows 10, PowerShell / Git bash) shipped two work items in one day, work item A (97 files, a new backend domain plus a frontend feature, two waves) and work item B (23 files, frontend only), both merged by the teammate as agreed with the owner. Audit sources: the exported tracker (`.beads/issues.jsonl`, 23 beads created that day), the planning documents of both items, the composed files, the CI pipelines, `./check.sh` on the merged trunk run by the owner (7 of 8 green, pytest 1400 passed, `beadloom ci` red in the owner's room and green in CI: see #353). Control case: the same teammate's morning bead, done under a hand-written task file that spelled out `./check.sh` and the COMPLETED format, carries a full COMPLETED with every rc and the room; the two afternoon items, done from the composed files alone, carry none. The agent does what it is shown.
    **What the manifest writes.** 16 files: for Claude Code `CLAUDE.md` (core, bd and Beadloom essentials, the project layer with the DoD, the STACK overlay), five roles and four commands (`task-init`, `coordinator`, `checkpoint`, `templates`); for Cursor the same five role files, byte-identical hashes, and `.cursor/rules/beadloom-flow.md` of 17 lines that says the roles exist and the Gate is the single source of truth. Grep of the Cursor role files: `check.sh` 0, `ISSUES.md` 0, `COMPLETED` 1 (tech-writer), `--claim` 1 (dev, test), `CHECKPOINT` 1 (dev). The composer's artifact kinds are `roles`, `commands`, `claude`, `docs`; a project fragment at `.beadloom/flow/roles/<role>.md` would have reached both tools' role files, but the adopter wrote the DoD into `.beadloom/flow/claude/CLAUDE.md`, the one kind with no Cursor counterpart, and nothing says which layer carries a rule to every tool. `.cursor/mcp.json` holds the owner's absolute path to the `beadloom` binary (`setup-mcp` writes `shutil.which("beadloom")`), the file is committed, so on the teammate's machine the MCP server cannot start from it.
    **What the flow then lost, item by item** (all measured on the merged trunk):
    1. DoD: the project's full check was never run for either item (no mention in documents, comments or issue entries); CI caught `ruff format` and nothing else was measured. COMPLETED comments with numbers on 2 of 23 beads (one of them the control case). Both review verdicts PASS with no tree measurement; item A's verdict says `review-brief unavailable (bd not on beadloom PATH in this shell)` and passes in prose. The mutation target list was extended to the new domain; the CI mutation job reports 21 survivors of 575, 6 of them in the new domain (an e-mail validator, two dataclass guards on each of two entities, a ranking builder), and nothing in the item names them, although the project layer rules a surviving domain mutant a test gap.
    2. Tracker discipline: 9 of 23 beads never started (`started_at` empty), item A's first wave carries no assignee, so `--claim` was not used; checkpoints on one bead; item A's second wave, six beads, created at 11:47 and closed at 11:57 one second apart with one identical `--reason`, after the code was done, so the refusing gate `complete_bead` was bypassed by plain `bd close`; descriptions 0–126 characters, the second-wave beads empty; the swarm molecule left open; the item B parent created twice (the agent closed the duplicate itself).
    3. Language: bead titles and item A's review verdict in English in a project whose layer rules Russian for every text; the rule lives only in the project layer Cursor never sees.
    4. Epic closure (the coordinator's duties in the project layer): item B's PRD/RFC/CONTEXT/PLAN left `Approved`; the issue entry the agent itself wrote ("closes on the landing commit") not archived; ROADMAP untouched, its "In progress" empty and its next item unrelated to either shipped item; `docs quality` reports item B's ACTIVE missing a template section; a hand-written `plan.json` for `bd create --graph` left in both document folders (the MCP `task_init` writes its plan to a temporary directory, so this one is the agent's, following the command text's relative `plan.json` from the document folder); the Windows surface drop and the `bd not on PATH` failure were written into bead comments and the project's own defect log, not into the Beadloom findings log the project layer names for findings about Beadloom.
    5. Room: the Windows-truncated surface (#353) was attested and committed as 183 pairs; CI then read `declared surface grew 183 → 375` and passed, the owner's room read 375 with 15 stale pairs under a dev build, and the release build had read 347 the day before: one trunk, three counts, and the committed one is the smallest. The new feature's operational settings were never provisioned on the host (the button ships live, the request answers 503): the PRD/RFC produced no provisioning bead and no role owns it.
    What went right: `## Axes` sections in both RFCs, `Tracker` cells filled with ids the tracker answered, graph and SPEC/DOC updated with sync-check green in CI, the export in every landing commit, an issue entry written to the template with a measurement, and the merge-slot ordering defect (#354) found and written into the adopter's handoff document.
    **Issue:** the Cursor adapter is parity in name only: the role files are shared, the layer that makes the roles a flow (claim, checkpoint, COMPLETED, close through the gate, DoD, language, closure duties) is composed for one tool, and every rule the Gate does not enforce is therefore absent on the other. The adopter closed the gap once with `check.sh` plus a hand-written task file, which is the measurement that the prose works when shown and that nothing else carries it.
    **Expected:** (a) `setup-agentic-flow --tool cursor` composes the same core, project layer and STACK overlay as `CLAUDE.md` into `.cursor/rules/` with `alwaysApply`, and the four commands as Cursor-readable rules; `config-check` reports a tool whose composition lacks a layer the other tool has, and the flow documentation says which layer (`roles`, `claude`, a future `cursor`) reaches which tool. (b) The DoD moves from prose into the gate: `complete_bead` today runs `beadloom ci` and the suite and closes on PASS, one bead per call, without asking for a COMPLETED comment, and a plain `bd close` is judged by nothing; `complete_bead` and `beadloom ci` refuse a closing bead with no COMPLETED comment carrying a measurement, a review bead with no verdict naming a tree measurement, and name a closed bead with no `started_at` or no comment as closed past the gate. (c) An epic-closure check: planning documents at `Done`, the item's issue entries archived, ROADMAP's in-progress section reconciled with the tracker, swarm molecules closed. (d) The language rule read by `docs quality` and by the tracker check (titles, comments). (e) `setup-mcp` writes a portable command (`beadloom mcp-serve` on PATH, or `uvx`), never one machine's absolute path. (f) One Beadloom command that runs the project's full check with per-command rc and a room line, so the adopter's `check.sh` is not needed. (g) the composed `task-init` text names an absolute path outside the document folder for the plan file, as the MCP `task_init` already does.
    **Workaround:** a hand-written task file per bead that spells out `./check.sh`, the COMPLETED format and the closure steps (the control case); or `.cursor/rules/` filled by hand from `.beadloom/flow/claude/CLAUDE.md`. Measured 2026-10-19 on this repository at `0f2fa2ec` (a 9.0.0 tree): all six claims hold, with two corrections — on a cursor-only project the core (439 lines) and the four commands ARE written, but under `.claude/` only, which no `.cursor/` file names, so Cursor reads the five roles and the 17-line stub, and the stub carries no `alwaysApply` front matter; `docs/guides/project-overlays.md` lists `.cursor/` for `roles` only but never says the other kinds skip Cursor, while `docs/guides/agentic-flow.md` claims parity. Two further defects: `init --bootstrap` writes the same absolute path into `.mcp.json`; `config-check` on a cursor-only project warns five times that `.claude/agents/<role>.md` is missing, a file `setup-agentic-flow` never writes for Cursor. Placed 2026-10-19 by the owner in BDL-083: (a), (e), (g) and the two further defects as S2 bead S2h `beadloom-ybxm` (RFC D13); (b) stays in the epic as `beadloom-ujm0`, a behaviour rule to agree before code, placed by S3's result; (c), (d) and (f) are features and are filed outside the epic by its non-goal as `beadloom-9yny`, `beadloom-vtul` and `beadloom-rkiu`.
    **Bead:** `beadloom-ujm0` (re-measured live on 2026-10-20 by BDL-083 S3d, `beadloom-d9te`; part (b). Parts (a), (e), (g) closed with `beadloom-ybxm`; (c), (d), (f) are the features `beadloom-9yny`, `beadloom-vtul`, `beadloom-rkiu` outside the epic; `beadloom-ba9w.26` and `beadloom-s9op` reproduce)
    **measured_on:** 2026-10-20 9.0.0

355. [2026-10-19] [MEDIUM] the branch-to-work-item binding reads `features/<KEY>` exactly, so a work item that ships in several pull requests (one branch per slice, `features/BDL-083-S2`) loses its declared axes, its focus document and the scope check on every branch but the first

    **Severity:** medium (the Gate's scope check, the `focus-document` medium of `waves` and the pre-commit axes judgement all read `NOT COMPARED` / `unmeasured` on such a branch, so a slice branch of a long epic runs with less measurement than its first branch, and nothing names the remedy)
    **Command:** `beadloom waves <six ready S2 bead ids>` on branch `features/BDL-083-S2` after S1 of BDL-083 merged from `features/BDL-083` (PR #106)
    **Context:** measured 2026-10-19 on `9b956965` by the coordinator of BDL-083 while activating S2. The plan printed `Declared axes: NOT COMPARED — the branch 'features/BDL-083-S2' names no work item among the planning documents` and `focus-document: unmeasured — the flow's routing and its planning documents were not read`; the same six beads on `features/BDL-083` were compared. BDL-083's PRD rules one PR per slice (ruling 1), and the flow's own trunk-based section says one PR per epic "or shippable slice", so a second branch for one work item is the flow's own case; the derivation that binds a branch to its documents reads the branch name as `features/<KEY>` and nothing else.
    **Issue:** two rules of the composed flow disagree — a work item may ship in several PRs, and a branch is bound to its work item only when it is named exactly `features/<KEY>` — and the second one wins silently: the measurements degrade and the plan says `NOT COMPARED` without saying why the branch did not bind or what name would.
    **Expected:** the binding reads the work-item key as a prefix of the branch name (`features/<KEY>` and `features/<KEY>-<anything>`), or the work item declares its branches in its ACTIVE/CONTEXT and the binding reads that; the plan's `NOT COMPARED` line names the branch shape it accepts. Workaround applied: the slice branch is named `features/BDL-083` again (the merged branch deleted first).
    **Bead:** `beadloom-bdnv` (re-measured live on 2026-10-20 by BDL-083 S3f, `beadloom-3jlv`)
    **measured_on:** 2026-10-20 9.0.0

351. [2026-10-18] [MEDIUM] `init --yes` on a monorepo with `backend/` and `frontend/` under `scan_paths` writes nodes for the frontend only; the Python backend under its own `pyproject.toml` gets no node and no preset

    **Severity:** medium (a first graph that omits one of the two projects is read as "the backend has no architecture", and every later `lint`, `ctx` and `sync-check` verdict on it is a verdict over nothing)
    **Command:** `beadloom init --yes` on `tests/fixtures/monorepo` (the monorepo fixture: `backend/pyproject.toml` + `uv.lock`, `frontend/` FSD, `.gitlab-ci.yml`)
    **Context:** measured 2026-10-18 on `14d89ecb` while building the fixture of BDL-083 S1g (`beadloom-483w`), Darwin arm64, Beadloom 9.0.0. `init --yes` wrote 7 nodes — `src`, `src-app`, `src-entities` and the rest, all under `frontend/src` — none under `backend/`, preset `monolith`, `scan_paths: [backend, frontend]`, no FSD rules. The fixture's `.beadloom/` was written by hand because of it. The same assumption as #332–#335: one project at the git root.
    **Issue:** the scanner finds the frontend's `src/` by its directory shape and finds no Python package because it looks for one at the root; a `pyproject.toml` below the root is not read as a distribution, so the preset and the rules are chosen from the frontend alone.
    **Expected:** `init` finds every `pyproject.toml` under `scan_paths` (the D6 rule of BDL-083), writes a node per found distribution's packages, and chooses the preset per project or names the mix; when it writes nodes for one of two found projects, its summary says which project got none.
    **Bead:** `beadloom-cn29` (re-measured live on 2026-10-20 by BDL-083 S3d, `beadloom-d9te`)
    **measured_on:** 2026-10-20 9.0.0

350. [2026-10-18] [LOW] `ctx --json` reports `framework: "jest"` for vitest spec files; the count is right and the name is wrong

    **Severity:** low (a wrong framework name in the context an agent reads; nothing else follows from it)
    **Command:** `beadloom ctx <frontend node> --json`
    **Context:** measured 2026-10-17 on an outside monorepo — the first adopter outside this repository: a Python backend under `backend/` (own `pyproject.toml` and `uv.lock`, run with uv), an FSD frontend under `frontend/`, a self-hosted GitLab CE pipeline, bd 1.0.4, Beadloom 9.0.0, Darwin arm64. Three new frontend nodes whose `*.spec.ts` files import `vitest`; `package.json` names no jest. `ctx --json` prints `"framework": "jest"` for all three with the right `test_count`.
    **Issue:** `context_oracle/test_layout.py:113` binds the `*.spec.*` / `*.test.*` patterns to the name `jest`, and nothing reads the imports or `package.json` to tell vitest from jest.
    **Expected:** the name comes from the test file's imports or the project's dependencies, or the field is omitted when only the pattern matched and the verdict says so.
    **Bead:** `beadloom-ogku` (re-measured live on 2026-10-20 by BDL-083 S3d, `beadloom-d9te`)
    **measured_on:** 2026-10-20 9.0.0

349. [2026-10-18] [LOW] a one-line edit in a spec file beside the code marks the node's document stale (`hash_changed`), and `sync-update --pair` re-attests 26 pairs to clear one test

    **Severity:** low (no wrong verdict about the code; a document is asked to attest a test it does not describe)
    **Command:** `beadloom sync-check`, `beadloom sync-update --pair`
    **Context:** measured 2026-10-17 on an outside monorepo — the first adopter outside this repository: a Python backend under `backend/` (own `pyproject.toml` and `uv.lock`, run with uv), an FSD frontend under `frontend/`, a self-hosted GitLab CE pipeline, bd 1.0.4, Beadloom 9.0.0, Darwin arm64, `tests.beside_code: true`. One expectation changed in `frontend/src/entities/<slice>/api/<name>.spec.ts`; the pair `<node>.md ↔ <name>.spec.ts` went `stale (hash_changed)`; `sync-update --pair` re-attested all 26 pairs of the node at once.
    **Issue:** a spec file inside a node's `source:` is paired with the node's document as if it were code, so every test edit demands a document attestation the document has nothing to say about. Sibling of #338 (the same indexing makes a test import a graph edge).
    **Expected:** test files pair under their own reason (or not at all) and `sync-update --pair` names the one pair it clears.
    **Bead:** `beadloom-fvi6` (re-measured live on 2026-10-20 by BDL-083 S3b, `beadloom-wvcc`)
    **measured_on:** 2026-10-20 9.0.0

348. [2026-10-18] [MEDIUM] incremental `reindex` creates no pair for a new spec file in a node's directory: `sync-check` says `untracked_files`, the hint sends the author to annotations, and only `reindex --full` clears it

    **Severity:** medium (a false stale with a hint that leads to source and document edits nobody needs)
    **Command:** `beadloom reindex && beadloom sync-check`, `beadloom sync-update --yes --pair`, `beadloom reindex --full`
    **Context:** measured 2026-10-17 on an outside monorepo — the first adopter outside this repository: a Python backend under `backend/` (own `pyproject.toml` and `uv.lock`, run with uv), an FSD frontend under `frontend/`, a self-hosted GitLab CE pipeline, bd 1.0.4, Beadloom 9.0.0, Darwin arm64. Two new spec files beside code under two frontend nodes, both nodes' documents already edited. `sync-check` rc 2, 16 pairs `stale`, reason `untracked_files: <new spec>`; the hint proposes a `# beadloom:<kind>=` annotation or a `beadloom:track` marker; `sync-update --yes --pair <doc>` answers that re-attestation does not clear `untracked_files`. `reindex --full` alone cleared it: 347 pairs fresh, rc 0, no annotation written.
    **Issue:** the file belongs to the node by `source:`; the incremental index did not open the pair, and the remedy the output names is the wrong one.
    **Expected:** incremental `reindex` opens pairs for new files under a node's directory; where it cannot, the `untracked_files` hint names `reindex --full` as the first outcome.
    **Workaround:** `beadloom reindex --full`.
    **Bead:** `beadloom-js85` (re-measured live on 2026-10-20 by BDL-083 S3b, `beadloom-wvcc`)
    **measured_on:** 2026-10-20 9.0.0

347. [2026-10-18] [MEDIUM] `untracked_files` is reported for a file that has its own node: a nested node's `source:` inside the parent's directory marks all the parent's pairs stale

    **Severity:** medium (a false stale on a document that did not change, about a file that has an owner)
    **Command:** `beadloom sync-check`
    **Context:** measured 2026-10-17 on an outside monorepo — the first adopter outside this repository: a Python backend under `backend/` (own `pyproject.toml` and `uv.lock`, run with uv), an FSD frontend under `frontend/`, a self-hosted GitLab CE pipeline, bd 1.0.4, Beadloom 9.0.0, Darwin arm64. New node `http-auth` with `source: backend/src/interface/http/routes/auth.py` and the annotation `component=http-auth` in the file; the directory `routes/` is the `source:` of the node `http-routes`. All six pairs of `http-routes` went `stale`, `reason: untracked_files`, `details: auth.py`. Naming `auth.py` in the parent's document does nothing: `doc_sync/engine.py` (`check_source_coverage`) credits only the parent's own pairs, the pairs of its `part_of` children, and a `<!-- beadloom:track=... -->` marker, and the output names neither.
    **Issue:** ownership by another node's `source:` or annotation does not count as coverage; the cause was found by reading the engine, not the output.
    **Expected:** a file owned by another node (by `source:` or by annotation) is not an untracked file of the directory's node; `details` names the owner and the two outcomes (`part_of` or `track`).
    **Workaround:** the `beadloom:track=<path>` marker in the parent's document.
    **Bead:** `beadloom-su66` (re-measured live on 2026-10-20 by BDL-083 S3b, `beadloom-wvcc`)
    **measured_on:** 2026-10-20 9.0.0

346. [2026-10-18] [MEDIUM] `symbols_changed` and `sibling_symbols_changed` survive the document edit they ask for: 62 pairs stay stale after the docs were updated, and the output does not say that only re-attestation clears them or which symbols changed

    **Severity:** medium (the shape of #182, closed 2026-08: the cause was narrowed, the remedy is still invisible from the output)
    **Command:** `beadloom reindex && beadloom sync-check`, `beadloom sync-update <ref> --yes`
    **Context:** measured 2026-10-16 on an outside monorepo — the first adopter outside this repository: a Python backend under `backend/` (own `pyproject.toml` and `uv.lock`, run with uv), an FSD frontend under `frontend/`, a self-hosted GitLab CE pipeline, bd 1.0.4, Beadloom 9.0.0, Darwin arm64. Code of six frontend nodes edited, their documents' Specification sections edited after that, then `reindex && sync-check`. Pairs with `hash_changed` became `ok`; 62 pairs with `symbols_changed` stayed `stale`, among them files that did not change (`sibling_symbols_changed` by node). Naming the new symbol in the document changed nothing. `sync-update <ref> --yes` per node cleared them.
    **Issue:** the output does not say that this reason is cleared only by attestation, nor which symbols changed, so the document's author cannot know what to describe or that describing it is not enough.
    **Expected:** for `symbols_changed` print the clearing action (`sync-update --yes` or `--pair`) and the symbols that changed.
    **Bead:** `beadloom-qvmp` (re-measured live on 2026-10-20 by BDL-083 S3b, `beadloom-wvcc`)
    **measured_on:** 2026-10-20 9.0.0

345. [2026-10-18] [LOW] docs-quality `section-not-in-use` reports an `Acceptance Criteria (overall)` section present in 0 of 1 PRD while the PRD holds it

    **Severity:** low (a wrong count in an advisory finding)
    **Command:** `beadloom docs quality` (through `beadloom ci`)
    **Context:** read by the adopter's reviewer on 2026-10-16 on an outside monorepo — the first adopter outside this repository: a Python backend under `backend/` (own `pyproject.toml` and `uv.lock`, run with uv), an FSD frontend under `frontend/`, a self-hosted GitLab CE pipeline, bd 1.0.4, Beadloom 9.0.0, Darwin arm64: the finding says the section is used by 0 of 1 PRD; the project's PRD carries the heading at line 113. Not re-measured here.
    **Issue:** either the heading match is stricter than the template's own text or the population counted is not the PRD that was read.
    **Expected:** the finding names the heading it looked for and the file it read, so a wrong count can be checked in seconds.
    **Bead:** `beadloom-2ryw` (re-measured live on 2026-10-20 by BDL-083 S3b, `beadloom-wvcc`)
    **measured_on:** 2026-10-20 9.0.0

344. [2026-10-18] [MEDIUM] `review-brief` for an epic's review bead prints `DECLARED SCOPE: none`, every file `OUTSIDE` and `0 document(s)` while the epic holds PRD, RFC and PLAN, over a base of 596 files against trunk

    **Severity:** medium (a review brief that declares nothing is a brief the reviewer has to rebuild by hand)
    **Command:** `beadloom review-brief <review bead of an epic>`
    **Context:** read by the adopter's reviewer on 2026-10-16 on an outside monorepo — the first adopter outside this repository: a Python backend under `backend/` (own `pyproject.toml` and `uv.lock`, run with uv), an FSD frontend under `frontend/`, a self-hosted GitLab CE pipeline, bd 1.0.4, Beadloom 9.0.0, Darwin arm64. The review bead carries no `refs:` of its own, the epic's documents are in the work item's folder, and the default base is the trunk branch, so the diff carries the previous stage's files too (see #330 for the same base in `scope-check`).
    **Issue:** the brief resolves scope from the bead alone and the base from trunk alone; a review bead of an epic has neither, and the brief does not say which of the two it lacked.
    **Expected:** the brief falls back to the work item's declared axes and documents when the bead declares none, takes the base from the branch's merge-base, and names both in its header.
    **Bead:** `beadloom-rehc` (re-measured live on 2026-10-20 by BDL-083 S3f, `beadloom-3jlv`)
    **measured_on:** 2026-10-20 9.0.0

343. [2026-10-18] [LOW] `snapshot compare` takes integers only, while `snapshot list` prints labels (`stage-1`, `wave-12`)

    **Severity:** low
    **Command:** `beadloom snapshot compare stage-1 wave-12`
    **Context:** read by the adopter's reviewer on 2026-10-16 on an outside monorepo — the first adopter outside this repository: a Python backend under `backend/` (own `pyproject.toml` and `uv.lock`, run with uv), an FSD frontend under `frontend/`, a self-hosted GitLab CE pipeline, bd 1.0.4, Beadloom 9.0.0, Darwin arm64: `'stage-1' is not a valid integer`. `services/commands/snapshot.py:100-101` declares both arguments `type=int`.
    **Issue:** the list surfaces a name the compare command refuses.
    **Expected:** `compare` accepts a label or a number, as `list` prints both.
    **Bead:** `beadloom-nbsf` (re-measured live on 2026-10-20 by BDL-083 S3e, `beadloom-8pzg`)
    **measured_on:** 2026-10-20 9.0.0

342. [2026-10-18] [MEDIUM] an annotated module pairs with the documents of two nodes: the annotation decides the pair, the enclosing `source:` directory keeps the ownership and the edges

    **Severity:** medium (two documents attest one module and the graph's edges go to the one the author did not name)
    **Command:** `beadloom sync-check`, `beadloom reindex`
    **Context:** measured 2026-10-16 on an outside monorepo — the first adopter outside this repository: a Python backend under `backend/` (own `pyproject.toml` and `uv.lock`, run with uv), an FSD frontend under `frontend/`, a self-hosted GitLab CE pipeline, bd 1.0.4, Beadloom 9.0.0, Darwin arm64. `# beadloom:component=http-app` on `interface/http/services.py` and `__main__.py`; the node `http-app` has `source: app.py`; the directory is the `source:` of `backend-interface`. Both modules pair with `http-app.md` and with the documents of `backend-interface`; `depends_on` edges to them land on `backend-interface`.
    **Issue:** the annotation resolves the document pair and not the owner, so the graph and the documents disagree about who the module belongs to.
    **Expected:** one owner per file, the annotation winning over the directory for pairs and edges alike, and `doctor` naming a file two nodes claim.
    **Bead:** `beadloom-kela` (re-measured live on 2026-10-20 by BDL-083 S3b, `beadloom-wvcc`)
    **measured_on:** 2026-10-20 9.0.0

341. [2026-10-18] [LOW] `forbid_import.from` is one fnmatch glob with no tag matcher: a layer-wide ban needs one rule per domain per library, and the inert copies are indistinguishable from a glob typo

    **Severity:** low (expressiveness; the adopter wrote ten rules where one would do)
    **Command:** `beadloom lint --strict` with `forbid_import` rules
    **Context:** measured 2026-10-16 on an outside monorepo — the first adopter outside this repository: a Python backend under `backend/` (own `pyproject.toml` and `uv.lock`, run with uv), an FSD frontend under `frontend/`, a self-hosted GitLab CE pipeline, bd 1.0.4, Beadloom 9.0.0, Darwin arm64. Moving `domain-no-io-imports-*` from one domain to two turned five rules into ten (`-<domain>-<library>`). `test_import_boundary` has `of: { tag: ... }`; `forbid_import` has no `from: { tag: ... }`, so "the `layer-domain` layer imports no httpx" cannot be one rule. The `*-os` copies are inert by `rule_liveness`, and that warning reads the same as a mistyped glob (see #328).
    **Expected:** `forbid_import.from` accepts the same matcher forms as `test_import_boundary.of`, a tag among them.
    **Bead:** `beadloom-rhfo` (re-measured live on 2026-10-20 by BDL-083 S3c, `beadloom-al1i`)
    **measured_on:** 2026-10-20 9.0.0

340. [2026-10-18] [MEDIUM] the node matcher in `require` reads one `kind`; a list is not parsed, so `has_edge_to: {{ kind: [domain, feature, service] }}` cannot be written and the rule degrades to `has_edge_to: {{}}`

    **Severity:** medium (a rule the author meant as "a component is `part_of` a domain, a feature or a service" is in force as "a component has some edge")
    **Command:** `beadloom lint --strict` with a `require` rule (`component-needs-parent`)
    **Context:** measured 2026-10-16 on an outside monorepo — the first adopter outside this repository: a Python backend under `backend/` (own `pyproject.toml` and `uv.lock`, run with uv), an FSD frontend under `frontend/`, a self-hosted GitLab CE pipeline, bd 1.0.4, Beadloom 9.0.0, Darwin arm64. `NodeMatcher` takes a single `kind`; the list form is not accepted, and the adopter wrote the weaker rule to keep the file loading.
    **Issue:** the rule language has no "one of these kinds", and the weaker rule it forces is silent about being weaker.
    **Expected:** `kind` accepts a list (any-of), or the loader refuses the list with a sentence instead of the author rewriting the rule.
    **Bead:** `beadloom-5v10` (re-measured live on 2026-10-20 by BDL-083 S3c, `beadloom-al1i`)
    **measured_on:** 2026-10-20 9.0.0

339. [2026-10-18] [HIGH] test-mirror resolution lets a deeper root with the same subpackage win: `backend/tests/unit/digest/test_sections.py` binds to `application/digest/sections.py`, not `digest/sections.py`, and nothing says two roots resolved

    **Severity:** high (a test bound to the wrong node without a warning; coverage, `ctx` and scenario verdicts all follow the binding)
    **Command:** `beadloom reindex`, `beadloom ctx <node> --json`
    **Context:** measured 2026-10-16 on an outside monorepo — the first adopter outside this repository: a Python backend under `backend/` (own `pyproject.toml` and `uv.lock`, run with uv), an FSD frontend under `frontend/`, a self-hosted GitLab CE pipeline, bd 1.0.4, Beadloom 9.0.0, Darwin arm64: a domain at `backend/src/digest/` and a feature at `backend/src/application/digest/`. Mirror roots are both `backend/src/` and every package under it; under the deeper root the directory `digest/` also holds code, `_resolve_in_root` returns `application/digest/sections.py`, and the deeper root wins. The same for `file_history/`.
    **Issue:** a directory with code satisfies the deeper root; the resolution that should need the module file to exist does not, and the two candidates are never reported.
    **Expected:** under a deeper root require the module file itself, not a directory that holds code; or report two resolutions of different depth and bind to none.
    **Workaround:** the folder form `tests/unit/digest/sections/test_*.py`: the directory `application/digest/sections/` does not exist and does not resolve.
    **Bead:** `beadloom-5xrz` (re-measured live on 2026-10-20 by BDL-083 S3d, `beadloom-d9te`)
    **measured_on:** 2026-10-20 9.0.0

338. [2026-10-18] [MEDIUM] a spec file beside the code is indexed as code: its import becomes a `depends_on` edge, `fsd-layers` judges a test's import as the module's, and the graph cannot tell a test edge from a code edge

    **Severity:** medium (a false edge at best; at worst a true layer violation in a test is fixed by hiding the import from the graph, and the graph then sees no edge at all)
    **Command:** `beadloom reindex`, `beadloom lint --strict`
    **Context:** measured 2026-10-16 on an outside monorepo — the first adopter outside this repository: a Python backend under `backend/` (own `pyproject.toml` and `uv.lock`, run with uv), an FSD frontend under `frontend/`, a self-hosted GitLab CE pipeline, bd 1.0.4, Beadloom 9.0.0, Darwin arm64, `tests.beside_code: true`. (1) `frontend/src/app/styles/base.spec.ts` imports an entity: the edge `app-styles → entities-<slice>` appeared and `fsd-layers` judged 58 edges instead of 57; the node document's "Depends on" describes a test. (2) In the second work item `KpiPanel.spec.ts` imported `@/app/styles` for a computed color: the edge `widgets-kpi-panel → app-styles` violated `fsd-layers` (error), `ci` rc 1 — a true finding Steiger reported as well. Fixed by loading the styles in `vitest.setup.ts` outside `scan_paths`, after which the graph sees no dependency of the test on `app-styles` at all.
    **Issue:** a test import and a code import are one kind of edge.
    **Expected:** edges carry whether their source is a test file; layer rules can exclude or include them explicitly; the node document lists test dependencies under their own heading.
    **Bead:** `beadloom-rq15` (re-measured live on 2026-10-20 by BDL-083 S3d, `beadloom-d9te`)
    **measured_on:** 2026-10-20 9.0.0

337. [2026-10-18] [MEDIUM] a `@node:` tag in a `.feature` file outside the scenario rules' glob is read by nobody: `ctx` shows no scenario, and one steps file for all scenarios binds to one node

    **Severity:** medium (the tag looks like a binding and nothing checks it)
    **Command:** `beadloom ctx <node> --json` after `@node:<node>` tags in `frontend/e2e/features/*.feature`
    **Context:** measured 2026-10-16 on an outside monorepo — the first adopter outside this repository: a Python backend under `backend/` (own `pyproject.toml` and `uv.lock`, run with uv), an FSD frontend under `frontend/`, a self-hosted GitLab CE pipeline, bd 1.0.4, Beadloom 9.0.0, Darwin arm64. `ctx` counts test files by `tests.patterns` under roots and beside code; the `@node:` tag is read only by `scenario-binding` and `scenario-coverage`, whose default glob is `tests/acceptance/features/**/*.feature`, and the project's features live elsewhere. To get the frontend e2e into `ctx` the adopter added the root `frontend/e2e`, a pattern `playwright: ["*.steps.ts"]` and `tests:` on the node; the steps file is one for all scenarios and binds to exactly one node, so the slice's `ctx` shows no e2e.
    **Issue:** the formula "tests bind three ways" promises the tag; outside the glob it is inert and unreported.
    **Expected:** `ctx` lists the scenarios tagged with the node on their own line, or `doctor` reports a `.feature` with `@node:` tags that no rule's glob reaches.
    **Bead:** `beadloom-wk6l` (re-measured live on 2026-10-20 by BDL-083 S3d, `beadloom-d9te`)
    **measured_on:** 2026-10-20 9.0.0

336. [2026-10-18] [LOW] `scope-check` reads only the table under `## Axes` with known axis names, so nodes the epic itself creates have no row form until the first wave lands and `impact` can see them

    **Severity:** low (the path to a green verdict exists and is not written anywhere)
    **Command:** `beadloom scope-check` in pre-commit after the first dev bead
    **Context:** measured 2026-10-16 on an outside monorepo — the first adopter outside this repository: a Python backend under `backend/` (own `pyproject.toml` and `uv.lock`, run with uv), an FSD frontend under `frontend/`, a self-hosted GitLab CE pipeline, bd 1.0.4, Beadloom 9.0.0, Darwin arm64. Rows kept in a separate table under their own heading were not read; only the `## Axes` table with the known axis names is. The adopter extended the main table with `branches` rows from `beadloom impact` over the new code after the first wave.
    **Expected:** the templates and `docs quality` say how a node the work item creates is declared in scope before it exists, or `scope-check` names the heading it read and the headings it ignored.
    **Bead:** `beadloom-xe1f` (re-measured live on 2026-10-20 by BDL-083 S3f, `beadloom-3jlv`)
    **measured_on:** 2026-10-20 9.0.0

325. [2026-10-14] [HIGH] a project root below the git root is not refused: `install-hooks` fails on a path, the hook bodies run without the project, and `sync-check --since` passes over two empty sides

    **Severity:** high (the owner's first team adoption was planned into a subfolder of a monorepo, with `.git` one level up; in that layout `sync-check --since` is green over every pair whatever changed, and nothing says so)
    **Command:** `beadloom init`, `beadloom doctor`, `beadloom install-hooks`, `beadloom sync-check --since <ref>`, `beadloom diff --since`, `beadloom review-brief`, `beadloom export`
    **Context:** read in the code at `c126ecff` on 2026-10-11, nothing run; filed during the ROADMAP re-rank of 2026-10-14. The project root is the current directory or `--project`, and no command searches upward for `.git`. With `.beadloom` in `frontend/` and `.git` above it: `install-hooks` builds `<project>/.git/hooks` (`services/commands/docsync.py:938`, the same in `services/commands/waves.py:288`) and fails — in a worktree too, since neither asks git for the real hooks path; the hook bodies git runs from the repository root call the commands without `--project`, so `scope-check` writes `NOT CHECKED`; `sync-check --since` reads `git show <ref>:<path>` with the path relative to the subfolder (`doc_sync/engine.py:879`, `:898`), both sides come back empty and every pair is called fresh — a false green; `diff --since` calls everything added for the same reason; `review-brief` mixes two path frames (git's and the project's); git activity on the dashboard reads as zero; `export` leaves `commit_sha` empty on purpose when the project root is not the repository root (`graph/federation/export.py:94`), so the portal's source links carry no revision either; the pages, tech-writer and room workflows are written under `<project>/.github/workflows`, which GitHub never reads. Covered by tests: the path translation in `git_baseline` and the empty commit in `export`. Nothing else is.
    **Issue:** half the tool degrades in a layout no command names as unsupported, and one of the degradations is a green verdict over an empty comparison. The owner's target topology (2026-10-12: every monorepo split into one repository per entity) makes the layout a transition-period case, so the fix is a refusal, not support.
    **Expected:** `init` and `doctor` say, in words and at a non-zero exit, that the git root is above the project root and that the project root must be the git root; `sync-check --since` refuses over a subfolder project instead of passing; the composed `CLAUDE.md` states the rule. The FSD-root-inside-the-repository key (a tree not under `src/`, the project root staying the git root) is a separate, optional stopgap, taken only if the frontend's split runs past about six months. Tracked by `beadloom-7pd6`.
    **Bead:** `beadloom-o71o` (re-measured live on 2026-10-20 by BDL-083 S3a, `beadloom-k6f1`)
    **measured_on:** 2026-10-20 9.0.0 (review-brief not run)

323. [2026-10-13] [MEDIUM] an `@x` API inside a slice group has no form both linters accept: Beadloom reads `invoice/@x/receipt`, Steiger reads `invoice/@x/payment/receipt/index`

    **Severity:** medium (a spec-following project that groups its entities and runs both linters, as `init` sets it up to, is red on one of them whatever it names the file; the specification's text does not settle it)
    **Command:** `beadloom lint --strict` after `beadloom init --yes`; `npm run lint:fsd` (Steiger 0.7.0, `@feature-sliced/steiger-plugin` 0.8.0, recommended set)
    **Context:** S2T (`beadloom-q2el`) on `features/BDL-082` at `2dbd308b`, Darwin arm64, CPython 3.13.7, Node 22.9.0. The probe is the entities example of `/docs/reference/slice-groups` (`entities/payment/{invoice,receipt,transaction}`, `entities/user`, `entities/product`, each slice with `model/`, `ui/` and an index) with receipt importing invoice through an `@x` API. Three namings, measured: `invoice/@x/receipt.ts` — Beadloom rc 0, the edge marked `via: @x`; Steiger `fsd/forbidden-imports` error. `invoice/@x/payment-receipt.ts` — Beadloom 2 errors (`fsd-layers`, `fsd-public-api`); Steiger the same error. `invoice/@x/payment/receipt/index.ts` — Beadloom 2 errors; Steiger clean. Beadloom names the importer by its folder name (`graph/rules/cross_imports.py:19`, "`<target's folder>/@x/<importer's folder name>`"); Steiger's `isCrossImportPublicApi` (`@feature-sliced/filesystem`) compares against the slice name relative to the layer, `payment/receipt`, which only the index form under a nested folder can match. An `@x` from a grouped slice to an ungrouped one (`invoice/@x/user.ts` imported by `entities/user`) is clean under both. `/docs/reference/public-api` writes `entities/A/@x/B` with flat slices only, and `/docs/reference/slice-groups` does not mention `@x`. S1's `@x` (`beadloom-r15q`) and S2a's groups (`beadloom-6e2o`) each hold alone; this is where they meet.
    **Issue:** the rule-engine SPEC's table "Where Beadloom and Steiger differ" lists five measured differences and not this one, and no overlay says how a grouped slice names its `@x` API. An adopter who follows Steiger's form gets two Beadloom errors; one who follows Beadloom's gets a Steiger error.
    **Expected:** a form both accept. Beadloom reading `@x/<group>/<slice>` (a folder with its index, Steiger's form) as the grouped importer's API beside `@x/<slice>` makes one exist; failing that, the difference is a row of that table and a sentence of the dev and review overlays, with the measurement. Owner's call which.
    **Bead:** `beadloom-ben1` (re-measured live on 2026-10-20 by BDL-083 S3c, `beadloom-al1i`)
    **measured_on:** 2026-10-20 9.0.0
    **Ruled 2026-10-20 by the owner** (BDL-083 S4 step 0, `beadloom-ba9w.28`): form A: Beadloom also reads `@x/<group>/<slice>` (a folder with its index, Steiger's form) as the grouped importer's API; it changes what `fsd-public-api` accepts, so its rule is agreed with the owner before code (`beadloom-ben1`).

324. [2026-10-13] [LOW] the `init` wizard cancelled at the graph review re-indexes and takes the verdict, and does not print the line naming the code no installed parser read

    **Severity:** low (one sub-branch of the wizard; the next command the cancel message names, `beadloom reindex`, prints the line)
    **Command:** `beadloom init` (the wizard), answering `cancel` at "Proceed with this graph?"
    **Context:** S2T (`beadloom-q2el`) on `2dbd308b`, with the TypeScript grammar made absent at `code_indexer.get_lang_config` and the specification's group example (8 TypeScript files, one real crossing `register → login`). Answer `yes`: "Indexed 0 symbols, 0 imports" and "8 TypeScript files, no parser installed — install beadloom[languages]", rc 0. Answer `cancel`: the cancel message, the reindex `services/commands/setup.py` runs because a graph file was written, a verdict over that index, rc 0, and no line. The echo sits under `if "reindex" in result:` (`setup.py:1929-1930`), and the reindex the cancel branch triggers is the one `setup.py` runs itself, so `result` never records it. S2a (`beadloom-6e2o`) states that every branch of `init` prints the line.
    **Issue:** the cancel branch prints a green verdict over an index that read no code, with nothing saying why, which is the vacuous pass the line was added to explain.
    **Expected:** the line follows any reindex `init` ran, the one in `setup.py` included; a case in `tests/integration/services/commands/setup/test_the_init_wizard_names_the_code_it_could_not_read.py` for the `cancel` answer.
    **Bead:** `beadloom-1vy3` (re-measured live on 2026-10-20 by BDL-083 S3d, `beadloom-d9te`)
    **measured_on:** 2026-10-20 9.0.0

317. [2026-10-11] [HIGH] `ctx` surfaces 2 of the 17 rule types and the Markdown output none; its matcher reads `ref_id` and `kind` while the linter's reads `exclude`, `tag` and `tag_prefix`

    **Severity:** high (the product's main promise — the context names what the Gate will judge — is false for 15 of 17 rule types, silently; the class ROADMAP names)
    **Command:** `beadloom ctx <ref>`, `ctx --json`, MCP `get_context`, `beadloom prime`
    **Context:** an outside static audit (2026-10-11) read `context_oracle/builder.py` and named it; verified by file and line on `c126ecff`. `_collect_constraints` (`builder.py:340-350`) marks a rule relevant only when `rule_type` is `deny` (reads `from`/`to`) or `require` (reads `for`); the `rules` table holds 17 types (`application/reindex/rules_loader.py:76-250`; `AUTHORING_KEYS` in `graph/rules/loader.py:1229-1255`, "exactly one of" enforced at `:1375-1378`). `_matcher_applies` (`builder.py:294-315`) reads `ref_id` and `kind`; the linter's `NodeMatcher.matches` (`graph/rules/types.py:115-137`) reads `exclude`, `ref_id`, `kind`, `tag`, `tag_prefix`, and the evaluators pass the node's tags. All five fields are stored in `rule_json` (`rules_loader.py:23-39`), so the data is there and `ctx` does not read it. The default Markdown output, `_format_markdown` (`services/commands/query.py:54-202`), never renders `bundle["constraints"]`: even the two types reach a reader only through `--json` and MCP.
    **Issue:** three silences on one field. Fifteen rule types (`layers`, `slice_public_api`, `slice_shape`, `forbid`, `check`, every coverage and binding rule) never appear as a node's constraints, and nothing says the list is partial. A tag-only or `tag_prefix`-only matcher counts as applying to every node, an `exclude`d node still matches, `require.has_edge_to` and `deny.unless_edge` are not read — so the two types that are shown can be shown on the wrong nodes. The text output shows nothing at all. An agent reads a node's context, sees no rule, and meets the rule on the Gate. `README.ru.md:175` promises "действующие правила по узлу" (#322). The AGENTS.md generator fell behind the same key list the same way (#179: "seven of the twelve keys" mapped), and that was held by a test binding the generator to `AUTHORING_KEYS`; `ctx` has no such test.
    **Expected:** one derivation of "which rules apply to this node", used by the linter and the context builder — `NodeMatcher` plus a per-rule-type localisation; a rule type that cannot be localised to a node is listed under its own heading with the reason, so the list is complete or says where it is not; the Markdown output renders the constraints; a test holds both readers to `AUTHORING_KEYS`. For Debt to zero (`beadloom-ba9w.12`, P1); ranked after the Vue adoption with the rest, by the owner's order of 2026-10-11.
    **Bead:** `beadloom-ba9w.12` (re-measured live on 2026-10-20 by BDL-083 S3d, `beadloom-d9te`)
    **measured_on:** 2026-10-20 9.0.0

319. [2026-10-11] [MEDIUM] `ctx` has no token budget; chunks are capped by count, ordered by section type rather than by the focus node, and cut among ties in no promised order

    **Severity:** medium (the bundle is not sized by what a caller can carry, and two runs can differ)
    **Command:** `beadloom ctx <ref>`, `beadloom prime`
    **Context:** named by the outside audit of 2026-10-11; verified on `c126ecff`. `collect_chunks` (`context_oracle/builder.py:219-249`) caps rows with SQL `LIMIT ?` (`max_chunks`, default 10 at `:45`); chunk length is unbounded. `estimate_tokens` (`:23-29`, `len(text) // 4`) is never called in the builder; its callers are `application/status.py:57-66` and the TUI, which report a size. `ctx` takes `--depth`, `--max-nodes`, `--max-chunks` and no budget (`services/commands/query.py:261-263`). Ordering (`:237-246`) is `CASE c.section` (spec, invariants, constraints, api, tests, else) then `c.chunk_index`; the `WHERE` is `d.ref_id IN (...)` over the whole subgraph; nothing ranks by graph distance or by focus-node ownership; chunks of different documents tie on (section rank, `chunk_index`) and `LIMIT` cuts among them in an order SQLite does not promise.
    **Issue:** ten chunks can be ten lines or ten pages; a neighbour's documents can spend the limit before the focus node's own; the cut is not reproducible; "under 2K tokens" for `prime` is unmeasured on the path that produces it.
    **Expected:** an explicit budget in tokens, with the estimator named as an estimate; the focus node before its neighbours; constraints and freshness kept whole under any cut; a deterministic tie-breaker (ref_id, document path); and the bundle names what it left out so a caller can ask for it. For Debt to zero (`beadloom-ba9w.14`).
    **Bead:** `beadloom-ba9w.14` (re-measured live on 2026-10-20 by BDL-083 S3d, `beadloom-d9te`)
    **measured_on:** 2026-10-20 9.0.0

320. [2026-10-11] [LOW] `bfs_subgraph` records an edge before the `max_nodes` check, so a bundle's edges can name a node its `nodes` does not hold

    **Severity:** low (a consumer that reads the bundle as a closed subgraph gets an edge into nowhere; no reader is known to break today)
    **Command:** `beadloom ctx --json`, MCP `get_context`
    **Context:** named by the outside audit of 2026-10-11; verified on `c126ecff`. `context_oracle/builder.py:190-199` appends the edge at `:192-194` ("Record edge regardless of visit status") before `len(visited) >= max_nodes` at `:198`; a neighbour whose `nodes` row is missing (`nrow is None`, `:206`) keeps its edge too.
    **Issue:** the subgraph's contract is undefined — neither an induced subgraph nor one with marked boundary edges — and the cap is where the two readings part.
    **Expected:** choose and state the contract: drop the edge (induced), or carry it with a marker (`outside: true`) so the boundary is visible; a test holds it at the cap. For Debt to zero (`beadloom-ba9w.15`).
    **Bead:** `beadloom-ba9w.15` (re-measured live on 2026-10-20 by BDL-083 S3d, `beadloom-d9te`)
    **measured_on:** 2026-10-20 9.0.0

321. [2026-10-11] [MEDIUM] the CI workflow holds a write token on every job, the self-hosted tech-writer job runs the PR branch's code with no same-repository condition, and fork runs need approval only from first-time contributors

    **Severity:** medium (a trust boundary that is not stated; no exploit is claimed, and the mitigation GitHub applies to `pull_request` is in force)
    **Command:** `.github/workflows/ci.yml`; the repository's Actions settings
    **Context:** named by the outside audit of 2026-10-11; verified on `c126ecff` and the live settings. `ci.yml:42-44` grants `contents: write` and `pull-requests: write` at the workflow level and no job sets its own, so every job — including those running PR code on GitHub-hosted runners — holds the write token. Trigger `pull_request` (`:24-26`) plus `workflow_dispatch`; no `pull_request_target`. `ai-techwriter` is `runs-on: [self-hosted, ai-techwriter]` (`:448`), checks out `github.event.pull_request.head.ref` (`:455`) with `AI_TW_PAT || github.token` persisted (`:465`), then runs `uv sync`, `beadloom reindex` and `python -m beadloom.ai_agents.ai_techwriter` from that checkout with `QWEN_API_KEY`, `QWEN_BASE_URL` and `GH_TOKEN` in the environment (`:526-544`); no fork condition anywhere. Repository: public; `default_workflow_permissions: write`; fork-PR approval policy `first_time_contributors`. Mitigation in force: on `pull_request` GitHub withholds secrets from a fork's run and makes its token read-only — but the self-hosted runner still executes the PR's code on a persistent machine that holds the API key. Also: `ci.yml:124-127` says the two `tests-locale` check-runs are "NOT yet part of main's live branch protection (7 required contexts, not the 9)"; the live protection measured 2026-10-11 holds all nine, both locale legs included. The comment is stale, and the outside reader reported it as the state of the repository.
    **Issue:** the workflow's trust boundary exists only as GitHub's defaults, and one comment in it contradicts the measured protection. A returning outside contributor's fork PR runs unattended on the self-hosted machine.
    **Expected:** `permissions: contents: read` at the workflow level, write on the jobs that need it, named; `ai-techwriter` guarded by `github.event.pull_request.head.repo.full_name == github.repository`; the repository set to require approval for all outside collaborators; the publish token's scope reviewed; the stale comment replaced by the measured state with its date; one paragraph in the CI documentation stating what the workflow trusts and what it does not. An ephemeral runner is later. Standalone item `beadloom-dlb6` (P1), right after BDL-082 by the owner's decision of 2026-10-11.
    **Bead:** `beadloom-dlb6` (re-measured live on 2026-10-20 by BDL-083 S3a, `beadloom-k6f1`)
    **measured_on:** 2026-10-20 9.0.0 (the workflow file read; the live repository settings not read)

316. [2026-10-11] [MEDIUM] a `## Axes` section written as `###` subsections reads as zero rows, and the commit gate then calls every owned path outside the approval

    **Severity:** medium (an advisory that fires on every owned path is an advisory that gets ignored; the class of #178)
    **Command:** the pre-commit scope check (`beadloom.application.declared_scope.scope_check`), `beadloom docs quality`
    **Context:** BDL-082's S1a and S1b commits were warned `outside-the-declared-axes` for every `rule-engine` path, although the RFC's axes rule `rule-engine` in. Measured on `features/BDL-082` at `2ab2a56b`: the check reads `RFC.md` (the first file of the work item, in sorted order, that carries the heading), not `axes.md`. Its `## Axes` heading is followed by five tables, each under its own `### (a)` to `### (e)` subheading, one per derivation target. The section reader ends a section at the next heading of any level, so the `## Axes` body is one blank line: 0 rows, 0 kept nodes, 0 bounded contexts. Against `30605b71` all 14 owned paths of the branch are reported outside. `axes.md` reads the same way (0 rows).
    **Issue:** two silences. The reader cuts the section at a subheading and says nothing about the tables below it, and `docs quality` reports those tables only as `NOT CLASSIFIED ... judged by nothing`, with no `empty-section` finding on a heading that read as zero rows. The check's verdict line states the paths it judged and never that it judged them against an empty scope.
    **Expected:** a `## Axes` section reads the tables of its `###` subsections (the shape a work item with several derivation targets naturally takes), or a section that reads as zero rows is an `empty-section` finding and the scope check states "0 axes read" beside its verdict instead of reporting every path. `beadloom impact --section` writes one flat section, so the shape that trips this is hand-assembled. Found by S1T (`beadloom-wvzg`); for Debt to zero (`beadloom-ba9w`).
    **Bead:** `beadloom-zuby` (re-measured live on 2026-10-20 by BDL-083 S3f, `beadloom-3jlv`)
    **measured_on:** 2026-10-20 9.0.0

314. [2026-10-10] [MEDIUM] `write_text_atomic` and `write_yaml_atomic` leave every file they write at mode 0600

    **Severity:** medium (silent; a shared checkout or a CI cache loses group read on files Beadloom rewrote)
    **Command:** `beadloom init`, and every command that writes through `infrastructure/atomic_io.py`
    **Context:** BDL-080 S3f made `init` write an adopter's `package.json` atomically and measured the mode: 0644 became 0600; a `rules.yml` written by `init` is 0600 from birth. The temp file `mkstemp` creates is 0600 and the rename keeps it.
    **Issue:** the atomic writers never copy the target's mode (or apply the umask) onto the temp file before the rename, so the write silently changes permissions.
    **Expected:** an existing target keeps its mode; a new file gets `0666 & ~umask`. S3f restored `package.json`'s mode in `steiger_script` only; the fix belongs in `atomic_io.py` with a case per writer. Found by S3f (`beadloom-af99.14`); for Debt to zero (`beadloom-ba9w`).
    **Bead:** `beadloom-ba9w.6` (re-measured live on 2026-10-20 by BDL-083 S3d, `beadloom-d9te`)
    **measured_on:** 2026-10-20 9.0.0

312. [2026-10-10] [MEDIUM] a rule-level `scope:` is read only by `layers` rules and accepted without a word on every other rule type

    **Severity:** medium (a key the author believes narrows the rule has no effect, and nothing says so)
    **Command:** `beadloom lint`, `beadloom config-check`
    **Context:** BDL-080 S2d declared this repository's `slice_public_api` and `slice_shape` rules and tried `scope: vitepress-site` as the brief asked; `scope: no-such-node-anywhere` was accepted just the same, on every rule type but `layers`.
    **Issue:** the loader rejects unknown keys elsewhere but lets `scope:` through on rule types that never read it, so the rule looks narrowed and judges the whole graph.
    **Expected:** the loader refuses `scope:` on a rule type that does not read it (naming the types that do), or every tag-selected rule reads it; `config-check` names a rule carrying a key its type ignores. Found by S2d (`beadloom-af99.10`); for the rules epic (`beadloom-j4gi`) or Debt to zero (`beadloom-ba9w`).
    **Bead:** `beadloom-ba9w.4` (re-measured live on 2026-10-20 by BDL-083 S3c, `beadloom-al1i`)
    **measured_on:** 2026-10-20 9.0.0

310. [2026-10-10] [LOW] a verdict-room scenario assumes the run lacks the `search` extra, so `--all-extras` turns 8 tests red with one cause

    **Severity:** low (a false red for anyone who runs the suite with every extra; CI is unaffected because no leg installs `search`)
    **Command:** `uv run pytest tests/acceptance tests/integration tests/self_check` after `uv sync --all-extras`
    **Context:** S2T measured the full tree in a worktree synced with `--all-extras`. `tests/acceptance/application/verdict-room/room_extras.feature`, scenario "a leg installing different extras is not entered, and says which", expects the reason to name `search` as the missing extra; with the extra present the reason never names it.
    **Issue:** one scenario's assumption about the environment takes down `test_room_dependent_assertions` (5), the self_check shipped-suite test and `test_bead14_s4_binding::...reddens_the_run` (its sabotage control). It looked path-sensitive on 2026-10-09; it is extras-sensitive, measured under `/private/tmp` with CI's extras (passes) and under `$HOME` with all extras (fails).
    **Expected:** the scenario picks an extra the run provably lacks, or skips with the reason when every extra is installed. Found by S2T; for Debt to zero (`beadloom-ba9w`).
    **Bead:** `beadloom-ba9w.2` (re-measured live on 2026-10-20 by BDL-083 S3a, `beadloom-k6f1`)
    **measured_on:** 2026-10-20 9.0.0

309. [2026-10-10] [LOW] the reference-parser self-check hands gherkin's `TokenScanner` a path where it takes text, so it breaks on gherkin >= 30

    **Severity:** low (a test defect; the product does not use the reference parser)
    **Command:** `uv run pytest tests/unit/graph/scenarios/test_scenario_binding.py`
    **Context:** `test_our_own_suite_parses_the_way_the_reference_parser_reads_it` passes a file path to `TokenScanner`; gherkin-official 42 (pulled by pytest-bdd 9) takes the text. Seen in every clean room of BDL-080 (see #311); all 755 acceptance scenarios pass under 9.0.0 + 42.0.1.
    **Issue:** the test couples itself to a gherkin API that changed at 30, and the lock keeps it green only by chance of the pin.
    **Expected:** `TokenScanner(path.read_text(encoding="utf-8"))`, which works on 29 and 42. Found by S2T; for Debt to zero (`beadloom-ba9w`).
    **Bead:** `beadloom-ba9w.3` (re-measured live on 2026-10-20 by BDL-083 S3f, `beadloom-3jlv`)
    **measured_on:** 2026-10-20 9.0.0

308. [2026-10-08] [MEDIUM] active-sync reconciles the bead table and leaves ACTIVE.md's header, 'Current bead' and checklist stale when the work item ships

    **Severity:** medium (the document the owner reads as a work item's status says 'Development' after the item shipped)
    **Command:** the pre-commit `beadloom active-sync`
    **Context:** BDL-078 shipped on 2026-10-08; its ACTIVE.md table read done on every row, its header read 'Last updated: 2026-10-05, Phase: Development', its Current Bead named a bead, a Progress item was unticked. The owner: «Почему у нас BDL-078 файл Active не актуален и не закрыт? У нас же был механизм по ACTIVE.md, он не работает?»
    **Issue:** the mechanism reconciles the bead-status table only (BDL-053); the header, the Current Bead line and the checklist are prose it never reads, so a closed work item keeps a development-time header.
    **Expected:** when every bead incl. the parent is closed, active-sync sets the phase and date, rewrites the Bead line to 'none — shipped', and reports unticked Progress items; docs quality names an ACTIVE whose epic is closed but whose header is not. Tracked on `beadloom-cnty`.
    **Bead:** `beadloom-cnty` (re-measured live on 2026-10-20 by BDL-083 S3f, `beadloom-3jlv`)
    **measured_on:** 2026-10-20 9.0.0

302. [2026-09-14] [MEDIUM] `review-brief` and `waves` take their subject from the checkout — the change from HEAD, the work item from the branch name — and neither accepts it as an option

    **Severity:** medium (no wrong code shipped; what is wrong is an instrument whose output describes a different change or no work item at all, with nothing on the command line that could correct it, so the only remedy is to rearrange the checkout around the tool)
    **Command:** `beadloom review-brief <bead>`, `beadloom waves <bead>`
    **Context:** BDL-071, two measurements a day apart by two roles.
    **Case 1 — the change under review, `review-brief` (R3, `beadloom-u7jp`, 2026-09-13).** The review of `release/5.0.0` ran while the main checkout was on `features/BDL-071`. `beadloom review-brief beadloom-u7jp` measured the checked-out `features/BDL-071` against `main`: its change inventory listed 7 planning and tracker files and none of the 10 files under review, so on a release branch the brief's primary pointer was empty. `--since` names the base of the comparison, and no option names its head.
    **Case 2 — the work item, `waves` (coordinator, 2026-09-14).** PR #75 was squash-merged, so the follow-up work for the same epic needed a new branch, first named `features/BDL-071-records` locally. `beadloom waves beadloom-tmgp` printed `the branch names no work item among the planning documents` and left the `focus-document` precondition unmeasured, exit 1. `waves` has no option that names the work item. The remedy in force is a local branch still named `features/BDL-071`, pushed by explicit refspec to `features/BDL-071-records`, because the remote `features/BDL-071` is the merged head and must not be overwritten.
    **Why one entry and not two.** Both instruments resolve a subject the user already knows from the state of the checkout, and neither lets the user state it. #230 (a suffix after the key names no work item) is the matching rule behind case 2, and fixing it would resolve `features/BDL-071-records`. It would not help case 1, a separate worktree, or the detached HEAD of #300, and each of those needs an explicit subject.
    **Expected:** every instrument that resolves a subject from the checkout also accepts it — a head ref for `review-brief`, a work-item key for `waves` — and prints the subject it used and where that came from, so a brief about the wrong change says so on its first line.
    **What is NOT established:** which other instruments resolve a work item or a change from the checkout. Only these two were met, and `scope-check` already has `--branch` (#300). No sweep was run.
    **Tracker:** not filed as a bead. The number is held by `beadloom-tmgp`, which recorded it.
    **Related:** #300 (the same resolution in CI, where no branch is checked out), #230 (the suffix matching rule), #273 (a clean room with no `.git` reports the same skip).
    **Bead:** `beadloom-ohu6` (re-measured live on 2026-10-20 by BDL-083 S3f, `beadloom-3jlv`)
    **measured_on:** 2026-10-20 9.0.0

301. [2026-09-14] [MEDIUM] a release's own "verified on the published wheel" sentences fail the Gate on the next version bump, and the suppression that excuses them is file-wide

    **Severity:** medium (no wrong release shipped; what is wrong is that the release flow requires a verification to name the release it was taken on, the audit reads that true sentence as a stale current-version claim, and the only remedy silences more than the sentence)
    **Command:** `beadloom docs audit`, and `beadloom ci` on a version-bump commit
    **Context:** BDL-071, 2026-09-13: R1 (`beadloom-2716`, 5.0.0) and R5 (`beadloom-h784`, 6.0.0). The width of the suppression was found by R3's review (`beadloom-u7jp`, minor 2).
    **What happened.** Measured before planning: bumping only the true current-version places left `beadloom ci` at rc 1, and the audit's stale findings were exactly three `version` mentions of 4.0.0. Two say "measured on the published 4.0.0 wheel", in `docs/domains/graph/components/graph-loader/DOC.md` and `docs/domains/onboarding/README.md`. The third says "Measured on this repository on 2026-09-11, against `4.0.0`", in `docs/services/cli.md`. Each stays true after the bump. Each got a `{path, fact, value}` triple in `.beadloom/config.yml`, on `release/5.0.0` and again on `main` for 6.0.0.
    **The suppression is wider than its sentence.** An ignore rule matches path, fact and value, and no line (`IgnoreRule`, `doc_sync/audit.py`), so the cli.md triple silences every 4.0.0 in cli.md. The config records the measurement, taken 2026-09-14: with cli.md:821, the current-release example, put back to 4.0.0 under a 6.0.0 manifest, `beadloom docs audit` exited 0 with "No stale mentions found" and 17 verified mentions where it had 18. What caught the regression was `tests/test_version_surface.py`, and it catches it only while cli.md:821 is the single audit-checked line of cli.md that states the current version.
    **Why it recurs.** `_extract_versions` matches every `\bv?\d+\.\d+\.\d+\b` outside a pin and has no notion of a dated past tense — #205 is that general form, and still open. What this entry adds is that the project's own release discipline now produces the sentence: a verification must name the release it measured, so every release that records one in a scanned document plants a finding for the next bump. BDL-071 avoided planting new ones only by a rule in its CONTEXT, that verification records go to `ROADMAP.md` and the issue log and never into a scanned document.
    **Expected:** a version beside a dated or attributed measurement ("measured on", "published", a date in the same clause) is read as history, not as a claim about the current version. Or a suppression can be scoped to a line or a sentence, so a triple excuses what it names and nothing else.
    **What is NOT established:** how an adopter's documents fare. Only this repository's three sentences were measured, and no count was taken of dated version sentences on another project.
    **Tracker:** not filed as a bead. The number is held by `beadloom-tmgp`, which recorded it.
    **Related:** #205 (the past tense, the general form, open), #253 (a dependency's version, resolved by attribution to a subject name), #190 (a version mentioned as an example).
    **Bead:** `beadloom-y3qu` (re-measured live on 2026-10-20 by BDL-083 S3a, `beadloom-k6f1`)
    **measured_on:** 2026-10-20 9.0.0

299. [2026-09-13] [LOW] `issue-number allocate` accepts an empty holder and writes a claim that names nobody, and `check` reports it clean

    **Severity:** low (the number is still unique and still written; what breaks is the property the ledger exists for — that every allocated number is HELD by a named work item)
    **Command:** `beadloom issue-number allocate --holder ""`, then `beadloom issue-number check`
    **Context:** BDL-070, 2026-09-13, reached by accident while filing #298.
    **What happened.** `allocate --holder ""` exited 0, allocated #298, and wrote `.claude/development/BDL-UX-Issues/0298.md` with an empty `**Holder:**` line. `check` then printed `No duplicate, unwritten or unclaimed number.` — the malformed claim read as clean.
    **How an empty holder arrives in practice — an EXTERNAL trigger, recorded because it is the realistic path.** `bd create ... --json` (bd 1.0.4) printed a non-JSON warning to STDOUT before the JSON object, because the title began with `test_` and bd judged it test data: `⚠ Creating test issue in production database … appears to be test data`. A script parsing stdout as JSON failed, the bead id came out empty, and the empty string went straight to `--holder`. The bead itself was created (`beadloom-jorg`). The bd half — a warning on the stream a `--json` caller parses — belongs to steveyegge/beads and is noted, not ours to fix.
    **Repaired here:** the #298 claim's holder and the #298 entry's tracker were both set to `beadloom-jorg` by hand, since there is no command to set a claim's holder; each repair says so in place.
    **Expected:** `allocate` refuses an empty or whitespace-only holder with a named error and allocates nothing; `check` reports any existing claim whose holder is empty.
    **Tracker:** `beadloom-l5jb`.
    **Related:** #298 (the entry this defect first produced).
    **Bead:** `beadloom-l5jb` (re-measured live on 2026-10-20 by BDL-083 S3f, `beadloom-3jlv`)
    **measured_on:** 2026-10-20 9.0.0

297. [2026-09-13] [MEDIUM] `beadloom review-brief --release` keeps withholding when the verdict lives on a separate review bead, and `bd show` defeats the withholding anyway

    **Severity:** medium (no wrong code shipped; what is wrong is an independence gate that reports itself in force while one ordinary command defeats it, and that cannot release in the shape the flow prescribes)
    **Command:** `beadloom review-brief <fix-bead> --release`, then `bd show <fix-bead>`
    **Context:** BDL-070, three consecutive review passes on 2026-09-13 — `beadloom-5tcc.10` (pass 3), `beadloom-5tcc.11` (final), `beadloom-5tcc.13` (confirmation) — each launched as the flow prescribes, as its own bead depending on the work it reviews.
    **What happened.** `--release` looks for a verdict **on the fix bead itself**. `/coordinator` places every review on a separate bead that depends on the reviewed work, so the verdict is never where `--release` looks and the author's account stays withheld after the verdict exists. Every one of the three reviewers then read that account through `bd show <fix-bead>`, which prints comments unconditionally. The confirmation pass recorded it: "I ran `bd show beadloom-5tcc.12` to read the fix bead's assignment, and it printed the author's CHECKPOINT and COMPLETED comments before I had measured anything."
    **Two defects, separable.** (1) `--release` cannot find a verdict placed on a bead that depends on the reviewed bead. (2) `bd show` is a withholding bypass that `review-brief` neither counts nor names — so "N comments withheld" is a population statement over the wrong population.
    **Why the reviews still stand:** each reviewer re-derived every figure it reported and said so, and stated that the withholding was defeated rather than leaving it to be discovered. The defect is in the instrument's report of independence, not in the verdicts.
    **Expected:** `--release` accepts a verdict on a bead that depends on the reviewed bead, or the flow records verdicts where `--release` looks; and the brief names the channels it does not cover, `bd show` among them.
    **What is NOT established:** whether an earlier review in this repository was materially steered through `bd show`. It was measured on these three passes only.
    **Tracker:** `beadloom-6rfz`.
    **Related:** #212, #219, #286 — the withholding defeated through the epic document, commit messages and the launch prompt. This is the fourth channel.
    **Bead:** `beadloom-6rfz` (re-measured live on 2026-10-20 by BDL-083 S3f, `beadloom-3jlv`; the owner's ruling is asked in PLAN.md, "S3 — rulings put to the owner")
    **measured_on:** 2026-10-20 9.0.0
    **Ruled 2026-10-20 by the owner** (BDL-083 S4 step 0, `beadloom-ba9w.28`): `beadloom-6rfz` stays outside BDL-083, where the PRD's non-goal keeps the flow-lesson beads.

295. [2026-09-12] [LOW] a node whose `extra.tags` is a truthy non-iterable fails every tag question in the run, and the indexer wrote it without complaint

    **Severity:** low (pre-existing on both sides of the change, and it takes a hand-written graph file to produce; what it costs when it happens is the whole run rather than the one node)
    **Command:** `beadloom lint`, and anything that reaches the rule engine
    **Context:** BDL-070, review pass 3 (`beadloom-5tcc.4`), 2026-09-12. Found while checking whether the second fix cycle's docstring matched its guard — it does not, and this is the case it does not cover.
    **What happened.** A node whose `extra` is a readable object but whose `tags` value is a truthy non-iterable — `{"tags": 3}` — reaches `set(declared)` at `graph/rules/node_tags.py:85` and raises `TypeError: 'int' object is not iterable` from inside the single pass over the table. One such row therefore fails every tag question in the run, not the question about that node. It is the shape of this epic's first review Major one level down: the malformation is in `extra["tags"]` rather than in `extra`.
    **Measured as pre-existing, which is why it was not repaired here.** Two fixture projects that are **not this repository** — one declaring a layer rule, one declaring only a tag-matched `deny` rule — each holding a node written `tags: 3` and reachable by no rule, indexed once and linted by `main`'s sources and by the epic's over the same index. **Both sides raise.** `main` reaches it through `liveness._GraphFacts.tags`, which already read every node's tags whenever any rule carries a tag matcher. So a verdict-neutral release is the wrong place to fix it.
    **The write side is silent too.** `graph/loader.py:474`–`478` puts every unmapped YAML key into `extra` untyped, so nothing rejects `tags: 3` when the graph file is written. The first thing that notices is a traceback at evaluation time.
    **A sixth shape the divergence table does not name:** a JSON array (`[]`, `["tier-web"]`). The existing `isinstance` guard covers it, and it diverges from the one-at-a-time reader exactly as the three scalars do.
    **Expected:** a node whose `extra.tags` is not a sequence is skipped like every other unreadable shape, with a row in `_DIVERGING_SHAPES` naming it — or the indexer refuses it at write time and says which node.
    **What is NOT established:** whether any real graph file in any project has this shape. The reviewer constructed it; nobody has seen one in the wild.
    **Tracker:** `beadloom-efcb`.
    **Related:** #294 (the same pair of readers, disagreeing on the shapes of `extra` itself), #268, #269.
    **Bead:** `beadloom-efcb` (re-measured live on 2026-10-20 by BDL-083 S3c, `beadloom-al1i`)
    **measured_on:** 2026-10-20 9.0.0

294. [2026-09-12] [LOW] `loader.get_node_tags` raises a bare `AttributeError` on a malformed `nodes.extra`, and disagrees with the batch reader beside it on four measured inputs

    **Severity:** low (pre-existing, and no wrong verdict follows from it; what follows is a traceback naming `json` or an attribute instead of the node, and two readers of one fact answering differently)
    **Command:** any command that reads node tags — `beadloom lint`, `ctx`, the TUI
    **Context:** BDL-070, the re-review `beadloom-5tcc.2`, 2026-09-12. Found while checking whether the fix for the first pass's Major 2 was redundant. **Not introduced by this epic** and deliberately not repaired inside a verdict-neutral release.
    **Measured** over a four-row `nodes` table, `graph/rules/node_tags.NodeTags.of(ref)` against `graph/loader.get_node_tags(conn, ref)`:

    | `extra` | batch reader | one-at-a-time reader |
    |---|---|---|
    | `null` | `set()` | raises `AttributeError` |
    | `3` | `set()` | raises `AttributeError` |
    | `"x"` | `set()` | raises `AttributeError` |
    | `{not json` | `set()` | raises `json.JSONDecodeError` |

    **Two things are wrong, and they are separable.** The exception is not derived from this project's base error, so a caller cannot tell "this row is unreadable" from a programming mistake. And the two readers of one fact disagree on all four shapes — the batch reader answers empty by design, because one unreadable row must not fail an evaluation that never asked about that node.
    **Why the disagreement is defensible and still worth recording:** the batch reader's tolerance is the whole reason it can read the table in one pass. The defect is not that they differ but that nothing says so where either is declared, which is the shape #268 and #269 record for two other reader pairs in this codebase.
    **Expected:** a malformed `nodes.extra` reaches the caller as an error this project defines, naming the node and the shape; and the two readers' difference is either removed or stated where both are declared.
    **What is NOT established:** how many callers of `get_node_tags` would see the raise. The reviewer measured the function, not its call sites.
    **Tracker:** `beadloom-ui47`.
    **Related:** #268, #269 (two readers of one fact, answering differently). The batch reader's own guard was added by BDL-070's first fix cycle, against the first review pass's Major 2.
    **Bead:** `beadloom-ui47` (re-measured live on 2026-10-20 by BDL-083 S3c, `beadloom-al1i`)
    **measured_on:** 2026-10-20 9.0.0

292. [2026-09-12] [LOW] the TUI lint panel branches on a severity the rule vocabulary does not contain, so its warning count is always zero

    **Severity:** low (the panel is a dashboard and decides nothing, but it is one of the surfaces an owner looks at to ask how much is wrong, and it answers `0 warnings` over 71 of them)
    **Command:** `beadloom tui`, the Lint panel
    **Context:** BDL-070, `beadloom-q6jh` (A4), 2026-09-12. Found while measuring what the panel renders before and after the bead's own change, and explicitly **not that bead's change**.
    **What happened.** `tui/widgets/lint_panel.py:19` and `:27` branch on `severity == "warning"`. The vocabulary is `VALID_RULE_SEVERITIES = frozenset({"error", "warn"})` (`graph/rules/types.py:29`), and every `Violation` carries one of those two. The branch is therefore dead: no finding ever takes it.
    **How it was proved.** Measured over this repository's own index in `room-beadloom-q6jh`, where `lint --strict` reports 0 errors and 71 warnings: the panel header renders `Lint ℹ 71 info`. The warning count and the warning icon are unreachable, and every `warn` finding renders in the `dim` info style.
    **Expected:** the panel reads the severity vocabulary the rule engine defines rather than a spelling of its own, so a finding the linter calls a warning is a warning on the screen.
    **What is NOT established:** whether any other reader of `Violation.severity` outside `graph/` carries the same spelling. One was found, by reading the two functions this bead had to touch; the class was not swept.
    **Tracker:** `beadloom-vu0a`.
    **Related:** #272 — the same shape at a different grain, a reader keyed on a form its producer does not emit.
    **Bead:** `beadloom-vu0a` (re-measured live on 2026-10-20 by BDL-083 S3c, `beadloom-al1i`)
    **measured_on:** 2026-10-20 9.0.0

291. [2026-09-12] [MEDIUM] the debt report reads `rules.yml` from two paths, and the product writes it to a third — so its rule-violation category is silently zero on every standard-layout project

    **Severity:** medium (no verdict is wrong: `beadloom debt` is not a Gate step. What is wrong is a health number that reads as measured and was never taken, which is the class this project's last three epics exist to remove)
    **Command:** `beadloom status`, the TUI debt gauge, the site dashboard, the MCP `get_debt_report` tool — every caller of `collect_debt_data`
    **Context:** BDL-070, `beadloom-q6jh` (A4), 2026-09-12. Found while wiring the layer population into the debt surface, and explicitly **not that bead's change**: the paths predate it.
    **What happened.** `application/debt_report/collect.py:239-243` resolves `<root>/rules.yml`, then `<root>/.beadloom/rules.yml`, and returns `(0, 0, {})` when neither is a file. The canonical location — the one `graph/linter.py`, `application/reindex/full.py`, `tui/data_providers.py`, `services/mcp_server.py` and `onboarding/scanner/rules_gen.py` all resolve — is `<root>/.beadloom/_graph/rules.yml`. A project laid out the way `beadloom init` lays it out therefore loads no rules here at all.
    **How it was proved.** Measured on this repository, over its own index: `_count_violations(conn, root)` returns 0 errors and 0 warnings, while `beadloom lint --strict` over the same index reports 0 errors and 71 warnings. `collect_debt_data` returns `error_count=0, warning_count=0`, so the `rule_violations` category scores 0 points out of the 71 it would score at the default `rule_warning` weight of 1.0.
    **Why it is filed rather than fixed.** The repair is one line — try the canonical location too — and it moves this repository's raw rule-violations score from 0 to 71 points. BDL-070 Release A ships no number that moves on upgrade, and a debt score is a number an adopter watches over time; a silent jump would be indistinguishable from a real regression.
    **Expected:** the debt collector resolves the rules file the way every other reader does, or one function resolves it for all of them.
    **What is NOT established:** what the score's trend history means across the repair. `metrics_history.json` holds points taken under the current behaviour, so the delta on the first run after a fix is an artefact of the fix rather than of the code, and nothing here says how that should be presented.
    **Guarded meanwhile:** `tests/test_every_surface_past_lint_states_the_population.py::TestTheDebtReportReadsRulesFromAPlaceNobodyWritesThem` holds the current behaviour, so the repair fails there first and the test that fails names this entry.
    **Tracker:** `beadloom-is2z`.
    **Related:** #287 — a declaration resolved from a path nothing writes to, reported as an absence rather than as a misdeclaration.
    **Bead:** `beadloom-is2z` (re-measured live on 2026-10-20 by BDL-083 S3c, `beadloom-al1i`)
    **measured_on:** 2026-10-20 9.0.0

287. [2026-09-12] [MEDIUM] a `.beadloom/config.yml` that cannot be read crashes `beadloom ci` with a traceback instead of a verdict — three shapes reach the same raise

    **Severity:** medium (an adopter's first-run experience, and the shapes of broken config no gate leg can report on, because the run ends before any leg runs)
    **Command:** `beadloom ci`
    **Context:** BDL-069, `beadloom-rqma.7`, 2026-09-12. Found while measuring the fix for #270 on a foreign two-package project.
    **What happened.** With `issue_log:\n  path: [unclosed` in `.beadloom/config.yml`, `beadloom ci` exits 1 with a `yaml.parser.ParserError` traceback from `infrastructure/scan_paths.py:33`, raised inside the reindex step. No gate line is printed, no step reports, and the user is shown a stack trace rather than a verdict. That is the shape this entry was FILED on; two more reach the same raise and are named below.
    **Why it is filed rather than fixed here.** `beadloom-rqma.7`'s declared scope is `ci-gate, doc-sync`, and the raise is in `infrastructure`. The bead made the two opt-in legs report an UNREADABLE config as "whether this project declares a document pair is unknown" — a skip that WARNs and names the file — and that branch is reachable from `_step_readme_pair` and `_step_issue_numbers` and is covered by tests. It is NOT reachable through `beadloom ci` today, because the run ends in `resolve_scan_paths` first. The claim in the SPECs is written against the step, and says so.
    **Expected:** every reader of `.beadloom/config.yml` reports a failure to READ it — not to parse it only — as a finding against the file, with the line and column YAML already gives where YAML has them, rather than propagating the exception. `resolve_scan_paths` is the first reader on the `ci` path and the place a verdict would have to start.
    **THREE SHAPES, and this entry covers all three since 2026-09-12.** It was filed naming one — YAML that does not parse — and `beadloom-qae9`'s fourth pass reproduced three, each reaching a traceback out of `resolve_scan_paths` through `beadloom ci`, each at rc 1: `yaml.parser.ParserError` for an unclosed list; `AttributeError: 'list' object has no attribute 'get'` at `scan_paths.py:34`, where `yaml.safe_load` SUCCEEDS and returns a document whose top level is a list rather than a mapping; and `UnicodeDecodeError` for a file that is not UTF-8. The three share one line — `yaml.safe_load(config_path.read_text(encoding="utf-8"))` and the `.get` on its result — which is why a fix measured against the filed shape alone would leave two live. **None of the three is a false green:** all print a traceback at rc 1, so the run is loud and useless rather than quiet and wrong.
    **What this entry does NOT cover**, stated so that a fix measured against it knows its own edges:
    - **A config that cannot be opened at all** — no read permission. `read_text` raises `PermissionError` from the same line, so the shape is the same by reading; it was NOT reproduced through `beadloom ci`, and the entry claims nothing about it. What WAS measured is one surface over: `chmod 000 .beadloom/config.yml`, then `beadloom issue-number check`, gives rc 0 and `it could not be read (PermissionError) — repair .beadloom/config.yml so it parses as a YAML mapping` — a remediation that is the wrong repair for this shape and hands a person an exception class name. That is `beadloom-ovam`, not this entry.
    - **A `.beadloom/config.yml` that is a DIRECTORY**, which is not a read failure anywhere: `read_declaration` tests `is_file()`, so it reads as absence and `issue-number check` says `No issue log is declared`. Defensible — a directory is not a config file anyone wrote — and recorded as the one input shape in this area that still answers a question it did not establish.
    - **Any reader of `.beadloom/config.yml` other than `resolve_scan_paths`.** That is the first reader on the `ci` path and therefore the one that decides the verdict; the others were not measured here.
    **Related:** #270 (the same file, read by the two opt-in legs, closed by this bead). `beadloom-ovam` (the remediation that misnames the repair for two of the shapes above).
    **Bead:** `beadloom-f016` (re-measured live on 2026-10-20 by BDL-083 S3a, `beadloom-k6f1`)
    **measured_on:** 2026-10-20 9.0.0

280. [2026-09-10] [MEDIUM] a room's `locale` dimension is the TEXT codec, and a run has a second one it never reports — the codec `argv` is decoded with

    **Severity:** medium (nothing on disk is wrong; three of PR #63's five red rows were reproducible on this laptop and two were not, and `beadloom rooms` reports no dimension that tells the two apart)
    **Command:** `beadloom rooms`
    **Context:** BDL-068 S6, `beadloom-0mdo.85`, diagnosing PR #63's red — two rows of `tests/test_locale_independent_io.py` that passed on the tree and failed on all six CI legs.
    **Measured on 2026-09-10,** Darwin 25.6.0 arm64 / CPython 3.13.7, under the knobs `ci.yml` sets on its locale leg (`LC_ALL=C PYTHONUTF8=0 PYTHONCOERCECLOCALE=0`): a child reports `locale.getpreferredencoding(False)` = `ascii` and `sys.getfilesystemencoding()` = **`utf-8`**. `beadloom rooms` in that same room prints `locale ascii` and nothing else about a codec. On Linux the same knobs make BOTH `ascii`. The census therefore describes the two rooms identically while they decode a command line differently, and the difference is not cosmetic: `subprocess` encodes `argv` with the parent's filesystem codec and CPython decodes it with the child's, so a source carrying `\xb1` crosses a command line in one room and is destroyed in the other.
    **The measurement that found it, from PR #63's own logs.** One defect, three shapes, all at byte offset 170 — the offset of the glyph in the probe: on `tests` (3.10-3.13) the parent's filesystem codec is `utf-8`, the child decoded `\xc2\xb1` as two lone surrogates at 170-171 and CPython refused the command; on `tests-locale (en_US.ISO-8859-1)` the parent's is `iso8859-1`, the child got ONE surrogate at 170 and refused it; on `tests-locale (C)` the parent's is `ascii`, so `os.fsencode` raised `UnicodeEncodeError` at 170 and no child was spawned at all. Both symptoms CI reported — a non-zero child AND an empty stdout — are one event, because a command that fails to decode prints nothing.
    **Where:** `application/rooms.py`. `codec_in_force()` reads `locale.getpreferredencoding(False)` alone and `locale_dimensions()` carries `locale` plus `locale_asked`; nothing in the module reads `sys.getfilesystemencoding()`. `docs/guides/parallel-waves.md` and `tests/room_simulation.py` both state that `LC_ALL=C PYTHONUTF8=0 PYTHONCOERCECLOCALE=0` "puts this process in the ascii room for real", which is true of the text codec and false of the filesystem codec.
    **Why it matters:** `beadloom-0mdo.50` made the locale leg enterable from a laptop, and that claim now covers half a room. This is the measurement of the other half: of PR #63's five red rows, the three that depend on the TEXT codec reproduce locally in the C and 8-bit rooms and were simply never run there, and the two that depend on the FILESYSTEM codec cannot be reproduced on macOS at all. A census that reported both codecs would have said so before the PR was opened, instead of leaving a role to guess at the platform — which the launch prompt for `.85` records as four rounds already lost to this shape.
    **Expected:** carry the filesystem codec as a dimension of its own, so a Darwin run under `LC_ALL=C` reads `locale ascii, fs utf-8` and a Linux run reads `locale ascii, fs ascii`. A declared leg cannot supply the value — the image decides it, not the workflow — so the honest comparison is the census's existing not-entered direction: a leg whose image this run cannot describe is not a leg this run entered. Reporting the value for the CURRENT room alone would already be worth the change, because it is the fact a developer needs before believing a local reproduction.
    **Not fixed in `.85`,** which is a test bead: the two rows were repaired by removing the channel (`python -` with the source on stdin, where PEP 263 fixes the codec at UTF-8), and `_run_under` now refuses a non-ASCII `argv` word so no future row can rebuild it. That removes the defect and does not close this entry — the census still describes the two rooms as one.
    **Two of our own defects are the evidence, and they are fixed rather than filed.** `tests/test_verdict_room_census.py` asserted a leg declaring `locale="C"` is never entered, and `tests/acceptance/steps/test_room_locale_steps.py` declared `en_US.ISO-8859-1` as a constant in a scenario asserting the leg was NOT entered. Both are the class #249 named — a locale name written down is a room somebody can be in — and both asserted the opposite of what is true on the leg that exists for the dimension. The second reddened two further rows in `tests/test_bead14_s4_binding.py` as collateral, because that bead runs the acceptance suite in an inner pytest.
    **The dimension IS enterable, and not from macOS — which is the remedy this entry asks for.** Re-measured on 2026-09-10 in a Linux container under the leg's own knobs: a child under `LC_ALL=C` decodes argv with `ascii` and refuses byte `0x80`, and one under `LC_ALL=en_US.ISO-8859-1` decodes argv with `iso8859-1` and refuses nothing. Both are the room macOS cannot be. So the honest instruction a developer needs is not "reproduce the locale leg locally" but "reproduce it in a Linux image", and a census that reported the filesystem codec is what would say which of the two is required. A first attempt at this bead reported the container as unavailable because the Docker daemon was down; the daemon's state is not the machine's capability, and starting it took twenty seconds.
    **Related:** #249 (a locale NAME is not a room; the spelling `ci.yml` publishes is not one macOS has), #248 (the locale as a room dimension at all), #240 (the C room reaches an adopter rather than us).
    **Bead:** `beadloom-wrkj` (re-measured live on 2026-10-20 by BDL-083 S3a, `beadloom-k6f1`)
    **measured_on:** 2026-10-20 9.0.0

279. [2026-09-10] [MEDIUM] `sync-update --yes --all` re-baselines the reference documents' SURFACE as well as the stale refs, and its help names only the second population

    **Severity:** medium (nothing is corrupted; a `warn` that had been standing on nine documents was cleared by a run whose stated purpose was the four stale refs beside it)
    **Command:** `beadloom sync-update --yes --all`
    **Context:** BDL-068 S6, `beadloom-0mdo.84`, running the standard fixpoint loop — revise the doc, re-baseline, re-run to a fixpoint — after a code change made four refs stale.
    **Measured on 2026-09-10.** `beadloom sync-check` at HEAD (`e1a082e`, my own changes stashed) reported rc 0, 453 pair(s) fresh, 0 stale, and NINE `surface drift` warnings: `README.md`, `README.ru.md`, `docs/architecture.md`, `docs/getting-started.md`, `docs/guides/bdd-scenarios.md`, `docs/guides/document-kinds.md`, `docs/guides/parallel-waves.md`, `docs/guides/project-overlays.md`, `docs/services/cli.md`. After `sync-update --yes --all` — run for four stale refs, none of them a reference document — sync-check reports **zero** surface-drift warnings. The run's last line does say `Re-baselined 9 reference doc(s).`, so it is disclosed in the output.
    **The gap is between the output and the help.** `--all` documents itself as "With --yes: re-baseline every currently-stale ref (for the fixpoint loop)", and the command's docstring adds "The claim is scoped to the pairs the run has grounds for — the STALE ones. A pair whose own file did not move is left unclaimed and its baseline stands." Both sentences are about pairs and refs. The reference-document surface is a third population, it is not stale, and nothing before the run says it will be touched.
    **Why it matters here rather than in general:** a surface warning is the only standing signal that a CLI, graph or `flow.yml` change may have left a hand-written guide behind, and one of the nine is `docs/services/cli.md` — the document the S6 review's Major 2 is about. Clearing nine of them as a side effect of a four-ref fixpoint moves a machine-checked signal into somebody's memory, which is the class this epic exists to remove, in the loop the epic's own roles are told to run.
    **Expected:** either scope `--all` to the stale refs its help names and give the reference-document re-baseline a flag of its own, or say in the help and BEFORE the run which documents will be re-recorded. The disclosure after the fact is not nothing, but it arrives when the record is already replaced.
    **Not fixed in `beadloom-0mdo.84`,** which is a fix bead for a different check; recorded with the nine names so the list survives the record that held it.
    **Related:** #245 (a line that fires on every run is discounted — this is the opposite, a line that stops firing for a reason unrelated to the document), #258 (freshness signals that cannot be taken in a clean room).
    **Bead:** `beadloom-4wps` (re-measured live on 2026-10-20 by BDL-083 S3b, `beadloom-wvcc`)
    **measured_on:** 2026-10-20 9.0.0

278. [2026-09-10] [MEDIUM] `setup-agentic-flow` writes `.claude/CLAUDE.md` and the four slash commands into a project whose flow declares `cursor` alone

    **Severity:** medium (nothing is lost and nothing is wrong on disk; the adopter is handed a second tool's entry point and four of its command files, and no check names them)
    **Command:** `beadloom setup-agentic-flow`
    **Context:** BDL-068 S6, found by `beadloom-0mdo.84` while fixing the role-map check's own tool population. The review that raised that fix (`beadloom-0mdo.70`, Major 1) stated as its premise that the check "builds a `CLAUDE.md` that `setup-agentic-flow` never wrote there". That half of the premise is false, and this entry is why: the command writes it.
    **Measured on 2026-09-10,** on a project built by `tests/adopter_flow.py`'s `CURSOR_ONLY` arrangement (`tools: [cursor]`), scaffolded through the same two calls the CLI makes — `generate_adapters(config, root)` then `scaffold(root, include_agents=False, config=config)`. Files present afterwards: `.cursor/agents/{dev,explore,review,tech-writer,test}.md`, `.cursor/rules/beadloom-flow.md` — and `.claude/CLAUDE.md`, `.claude/commands/{checkpoint,coordinator,task-init,templates}.md`.
    **Where:** `onboarding/agentic_flow_setup.py` — `scaffold()` composes the command set and calls `_scaffold_claude_md()` unconditionally. Only the role adapters are derived from `config.tools`, and they are derived by `role_adapters.generate_adapters`, which the CLI calls separately. The command's own help already describes the gated behaviour: "for `claude` to `.claude/agents/*` (+ `.claude/commands/*` + a per-project `.claude/CLAUDE.md`), for `cursor` to `.cursor/agents/*`".
    **Why it matters:** it is the tool-population class this slice has now found in three modules — `role_map` composed Claude's map for every project (fixed in `.84`), `orphaned_adapters` takes its tool population from a constant (#277), and this one WRITES for a tool nobody declared. The writer's direction is the one an adopter sees first, and it is the direction that makes the other two harder to reason about: a cursor-only project holds a `.claude/CLAUDE.md`, so "the file that project does not have" is not the argument for any of them. Nothing reports it either — `orphaned_adapters` reads the two agent directories and not `.claude/CLAUDE.md` or `.claude/commands/`.
    **Expected:** either gate the two artifact kinds on `"claude" in config.tools` and say so where the command already promises it, or state in the command's output and the SPEC that the Claude entry point is written for every project regardless of `tools:` and give the reason. The second is a defensible answer — `CLAUDE.md` also carries the per-project auto-regions — and it is currently neither taken nor written down, which is the defect.
    **Not fixed in `.84`, deliberately:** the fix is a behaviour change to the scaffold, whose write policy `beadloom-0mdo.67` settled eight days ago for a different question, and a bead about a CHECK's population should not also decide a WRITER's.
    **Related:** #277 (the same population as a constant, in the orphan check), #252 (the class the role-map check exists to close), #191 (the last time one command answered one question two ways).
    **Bead:** `beadloom-nxiy` (re-measured live on 2026-10-20 by BDL-083 S3d, `beadloom-d9te`)
    **measured_on:** 2026-10-20 9.0.0

277. [2026-09-09] [LOW] the orphan check's role population is the manifest and its tool population is a constant, and only the first is stated

    **Severity:** low (no third tool ships today, so nothing here can produce it; it reaches an adopter before it reaches this repository)
    **Command:** `beadloom config-check`
    **Context:** BDL-068 S6, `beadloom-0mdo.69` re-asking its questions of `beadloom-ec1a`, which reports the role adapters a dropped tool leaves behind.
    **Measured:** `orphaned_adapters` opens `for tool, agent_dir in TOOL_AGENT_DIRS.items()` and keeps a manifest row only when its parent equals one of the two directories that constant holds. With `tools: [claude]`, a manifest recording `.windsurf/agents/dev.md` and that file on disk, the check returns zero orphans and states no population it could not enter. The control is in the same run: `.cursor/agents/dev.md` under the same configuration IS reported.
    **Why it matters:** the docstring makes exactly this argument for the other axis — "a role a later release renames or retires is still reported, because the record of the write does not depend on the roles this release happens to compose" — and the code does not make it for tools. It also names its limits carefully and names only the deleted-manifest one, so a reader has been told where the check is blind and this is not in the list. The adopter who meets it is the one who scaffolded under a release that shipped a third tool and upgraded to one that does not.
    **Expected:** either the tool is derived from the manifest row's own directory, which is where the record of the write already is, or the constant's role as the population is stated beside the limit that already is.
    **Held by:** `tests/unit/application/waves/test_the_populations_the_last_four_beads_report_over.py` (the path corrected 2026-10-26; the entry first named it at the tests root), `FINDING BDL-068.S6-9`, `xfail(strict=True)`, with the silence pinned beside it — the file on disk, the manifest row present, zero orphans. Verified by mutation: deriving the tool from the row's directory turns it red as XPASS.
    **Related:** #191 (one command answering one hand edit two ways), #268-#273 (this bead's other findings).
    **Bead:** `beadloom-94ow` (re-measured live on 2026-10-20 by BDL-083 S3d, `beadloom-d9te`)
    **measured_on:** 2026-10-20 9.0.0

275. [2026-09-09] [MEDIUM] a bead qualifies as a work item by depending on the plan, so a one-bead plan is held against the bead that blocks on it

    **Severity:** medium (the report is `derived`, its reason is empty and its line is reassuring; the population it describes is the plan's own bead)
    **Command:** `beadloom waves <bead>`
    **Context:** BDL-068 S6, `beadloom-0mdo.69` re-asking its questions of `beadloom-0mdo.83`, which shipped the population notice on the same day. The notice exists because three beads of this slice were lost by hand-listing ids (#274).
    **Measured on this repository's own tracker (870 beads):** `beadloom waves beadloom-0mdo.69` reports `every ready bead under beadloom-0mdo.70 is in this plan (0 of 1 bead(s) under beadloom-0mdo.70 are ready)`. `beadloom-0mdo.70` is the S6 REVIEW task. Its population is one bead — `beadloom-0mdo.69`, the bead the plan was asked about — because `beads_under` is a childless bead's own blockers and nothing else. The right answer is available and loses on size: for that plan there are exactly two candidates, `beadloom-0mdo.70` at 1 and `beadloom-0mdo` at 94, and `_narrowest` takes the minimum. `beadloom waves beadloom-0mdo.14` resolves to `beadloom-0mdo` correctly, because `.14` is a child and nothing blocks on it alone.
    **Why it matters:** the line is the reassuring form of the shape this epic exists to remove — a clean statement over a population of one, with `derived` true and no reason recorded. It is worse than silence, because a coordinator reading it has been told the plan holds everything ready under its work item. And it fires exactly where #274 happened: a plan of ONE bead, which is the single-bead wave this project runs constantly.
    **Expected:** a candidate work item has children. `beads_under` already distinguishes the two halves it sums — the parent-child closure and one dependency step — and a candidate whose closure is empty is a blocker rather than an item. Measured on the same tracker: under that rule `beadloom-0mdo.69` resolves to `beadloom-0mdo`, 94 beads, which is the answer `.14` already gets.
    **Workaround, in force:** name the item. `derive_population(..., work_item=...)` stops the search, and a caller that passes `--parent` is answered about the item it asked for.
    **Held by:** `tests/unit/application/waves/test_the_populations_the_last_four_beads_report_over.py` (the path corrected 2026-10-26; the entry first named it at the tests root), `FINDING BDL-068.S6-7`, `xfail(strict=True)`, with the measured attribution and both candidates' sizes pinned beside it. Verified by mutation: restricting candidates to beads that are somebody's parent turns it red as XPASS.
    **Related:** #274 (the defect the notice answers), #245 (a line that fires on every run is a line its reader discounts — this one is the opposite failure, a line that reassures on every run).
    **Bead:** `beadloom-jd2g` (re-measured live on 2026-10-20 by BDL-083 S3f, `beadloom-3jlv`; closed 2026-10-26 — fixed by `beadloom-btyv` at `7de551c8` under #458, the same class: a candidate work item is a bead the census names as some bead's parent; the strict xfail that held this entry removed because it passes)
    **measured_on:** 2026-10-20 9.0.0

273. [2026-09-09] [MEDIUM] a clean room states the CAUSE of its missing freshness baseline and never the population, and about forty verdicts in one epic were read as green over it

    **Severity:** medium (the instrument is honest and the claim is not, and the claim is what was written down forty times)
    **Command:** `beadloom clean-room <bead>` then `beadloom ci` inside the room
    **Context:** BDL-068 S6, `beadloom-uzck` measured it and `beadloom-0mdo.69` judged it. The clean room is the instrument every bead of two epics reports its verdict from.
    **Measured, twice, in two rooms:** `beadloom ci` reports `::notice::sync-check WARN: 0 pair(s) fresh, 450 NOT VERIFIED (no baseline — index rebuilt)`, while the same gate on the tree found the three stale pairs `beadloom-uzck`'s own change had created. Reproduced independently in `room-beadloom-0mdo.69` at the same numbers. A second step enters zero in the same room and says so as plainly: `scope-check SKIP: skipped — no branch is checked out`. The room's own report states the limit as a cause — "no .git, so a freshness check inside it has no baseline" — and carries no number, in both the human line and `RoomBuild.detail`.
    **Why it matters:** rc 0 with zero `::error` is what "green in a clean room" is written from, and it absorbs a `WARN` whose population was zero. This epic's own constraint is that the unresolved population is part of every answer, and 0 of 450 is that answer where "no baseline" is its cause.
    **Expected — and the three options are not equivalent.** The room must NOT carry a baseline: `.git` or the tree's index would import the freshness state the room exists to exclude, which is BDL-UX #243 in the other direction, and a room with no commits cannot hold a document-to-commit relationship truthfully. The room SHOULD hand over the number, because the project root is already in hand where the caveat is printed and a number is the form of a caveat that survives being skimmed. And the CLAIM must name it, because the claim is what forty verdicts were written in: "green in a clean room over N files, with doc freshness unverified over 0 of 450 pairs" is the same verdict, attributed.
    **Held by:** `tests/test_the_room_and_the_claim_it_supports.py`, `FINDING BDL-068.S6-6`, `xfail(strict=True)` on the room's clause, with the Gate's own honest line held beside it so a later simplification of either cannot remove the only place the population is stated.
    **Related:** #181 (a room's verdict is not the tree's), #258 (an expected red that trained a discount), #266 (the other thing the room's absent `.git` reaches), #243 (why a baseline must not be carried in).
    **Bead:** `beadloom-3bzw` (re-measured live on 2026-10-20 by BDL-083 S3a, `beadloom-k6f1`)
    **measured_on:** 2026-10-20 9.0.0

272. [2026-09-09] [MEDIUM] the `focus-document` medium reads the first cell of every table row in the file, so its population is neither the bead table nor the bead column

    **Severity:** medium (a false red on a bead table that numbers its waves first, and a false green on a bead named only by a table about something else)
    **Command:** `beadloom waves`
    **Context:** BDL-068 S6, `beadloom-0mdo.69`. `beadloom-0mdo.75` shipped the medium so a wave states the document every bead of a work item writes, and `FocusDocument.row_cells` is documented as "the FIRST cell of every markdown table row in the file", justified as "the column an ACTIVE table names its bead in".
    **Measured, on projects built to be arranged differently:** with a bead table headed `| Wave | Bead | Status |`, the check reports `failed — 2 of 2 bead(s) of this plan write into a focus document no row of it names` about a document that gives each of them a row of its own. With a bead named only by a second table — `| Bead | Why it was not done here |`, the deferral shape this repository's own `active-table` documents — the check reports `passed — each writes a line of its own` about a bead the status table has no row for.
    **Why it matters:** both halves are claims about an arrangement rather than about the flow. The column is a convention, and the population is every table row rather than the bead table's. Measured on this repository: 0 of 58 `ACTIVE.md` documents carry a short-form bead id outside the status table, and 28 of the 58 carry no bead-status table `active_table.find_status_column` can find at all — including BDL-068's own, where the medium still collects 35 first cells from four other tables. So neither face can be produced here, which is BDL-UX #240's condition again.
    **Expected:** the medium reads the bead table, through the same reader `active-sync` locates it with — a header whose first cell is `Bead` followed by an alignment row — and reports a document that holds no such table as a population it could not enter rather than as rows.
    **Held by:** `tests/test_the_flow_checks_an_arrangement_that_is_not_ours.py`, `FINDING BDL-068.S6-5`, two `xfail(strict=True)`, one per face, each with the measured verdict pinned beside it.
    **Related:** #257 (the medium's own entry), #268 (the two readers this computation spends), #210 (the ambiguity `names_bead` already refuses to guess at).
    **Bead:** `beadloom-v0z5` (re-measured live on 2026-10-20 by BDL-083 S3f, `beadloom-3jlv`)
    **measured_on:** 2026-10-20 9.0.0 (by the strict xfails that pin it; waves not run on such a table)

271. [2026-09-09] [HIGH] a ledger file the claim reader drops is a free number, so the allocator hands out a number two writers then hold

    **Severity:** high (the collision the allocator exists to make impossible, produced by the allocator, silently)
    **Command:** `beadloom issue-number allocate`
    **Context:** BDL-068 S6, `beadloom-0mdo.69`. `beadloom-0mdo.66` allocates a number by `os.open(O_CREAT | O_EXCL)` of one claim file per number, and the file name IS the allocation.
    **Measured:** `read_claims` keeps a `*.md` whose stem matches `^(\d{1,6})$` and drops every other file in the ledger without reporting one. With a ledger holding `0003-the-clean-room-convention.md` and a log whose highest number is 2, `read_claims` returns `()`, `allocate_number` computes candidate 3, creates `0003.md` because that name is free, and returns 3. Two writers now hold #3 in two files. `check_issue_numbers` afterwards reports `claims=1` and one `unwritten-claim` — a finding about the wrong thing — and says nothing about the file it could not read.
    **Why it matters:** the name the reader drops is the name the module's own docstring invites. The claim file is described as "where the incident's body grows when the log becomes a composed view of the ledger", and a body grows a title. The failure is silent in both directions: nothing reports the unread file, and the number it holds is handed out as free — which is the mechanism BDL-UX #187, #211 and #253 were filed about, arriving through the door built to close them.
    **Expected:** a claim is the number at the start of the file name, so `0003-the-clean-room-convention.md` holds #3; and a `*.md` in the ledger that states no number at all is reported as a population the reader could not enter, never dropped.
    **Held by:** `tests/test_the_flow_checks_an_arrangement_that_is_not_ours.py`, `FINDING BDL-068.S6-4`, `xfail(strict=True)`, with the whole collision pinned beside it. Verified by mutation: relaxing the stem pattern to a prefix match turns it red as XPASS.
    **Related:** #187, #211, #253 (the collisions the allocator answers), #267 (the check's stated population).
    **Bead:** `beadloom-jkiy` (re-measured live on 2026-10-20 by BDL-083 S3f, `beadloom-3jlv`)
    **measured_on:** 2026-10-20 9.0.0

269. [2026-09-09] [MEDIUM] a one-hyphen alignment row is valid GitHub Flavored Markdown and reaches the approved-node list as an axis named `-`

    **Severity:** medium (a finding against a document that is correct, in the list `scope-check` compares every commit against)
    **Command:** `beadloom docs quality`, `beadloom scope-check`, and the `docs-quality` step of `beadloom ci`
    **Context:** BDL-068 S6, `beadloom-0mdo.69`. This is BDL-UX #244's own class inside the component that was lifted to end it.
    **Measured:** `doc_sync/tables.py`'s `_SEPARATOR_CELL_RE` is `^:?-{2,}:?$` and demands two hyphens. GitHub Flavored Markdown's delimiter row holds hyphens with optional colons and one hyphen is a well-formed cell, so `|-|-|-|-|-|` is a valid alignment row that `table_blocks` returns as DATA. `read_axes_section` over a `## Axes` section written that way returns two rows where the document states one: `axis='-'`, `node=''`, `in_scope=None`, and `check_axes_section` reports it as `axis-without-a-scope-decision`. `application/active_table/table.py`'s `is_separator_cells` answers the same row correctly, so the two predicates disagree and the lifted one is the wrong one.
    **Why it matters:** the kept rows of the `## Axes` section are the approved-node list a commit is judged against, and a phantom row enters it. The document's author has no repair except changing a spelling their Markdown renderer is indifferent to. Nothing here produces it because this repository writes `| ------ |`, which is the arrangement question BDL-UX #240 records.
    **Expected:** `^:?-+:?$`. The predicate answers what the format defines rather than what this repository happens to write.
    **Held by:** `tests/test_two_readers_of_one_markdown_table.py`, `FINDING BDL-068.S6-2`, two `xfail(strict=True)` — one on the predicate and one on the section it reaches. Verified by mutation: widening the regex turns both red as XPASS.
    **Related:** #244 (the same class, first instance), #268 (the second reader that gets this right).
    **Bead:** `beadloom-5e8r` (re-measured live on 2026-10-20 by BDL-083 S3f, `beadloom-3jlv`)
    **measured_on:** 2026-10-20 9.0.0

268. [2026-09-09] [MEDIUM] two readers of one markdown table row, and the component lifted so a third could not be wrong is one of them

    **Severity:** medium (0 disagreements on this repository's 259 planning documents, so nothing here can produce it; the two readers meet inside one computation and one document)
    **Command:** `beadloom waves`, `beadloom active-sync`, and every check that reads a `## Axes` section
    **Context:** BDL-068 S6, `beadloom-0mdo.69`. `doc_sync/tables.py` was lifted by `beadloom-0mdo.46` after two readers of one fact disagreed twice in one slice, and its docstring states the purpose: "a third reader cannot be wrong about it a third time" (#213, #244, #259).
    **Measured:** `application/active_table/table.py:33` splits a row with its own body — `stripped.strip("|").split("|")` — and carries its own separator predicate. It is older than the component and does not spend it. A shape derivation over the parsed source finds exactly four `split("|")` sites in `src/beadloom`: two are row readers and two belong to `guards/surface.py` and are about tool matchers. The two row readers answer three measured rows differently: `|` and `||` are not a row to `cells_of` and one empty cell to `split_table_row`, and `|| a | b ||` is four cells to the first and two to the second.
    **Why it matters:** the `focus-document` medium spends BOTH in one computation — it collects a document's rows with `tables.cells_of` and asks `active_table`'s `names_bead` about the cells it got — while `active-sync` reads the same document with `split_table_row`. A row written `|| beadloom-x.1 | dev | done ||` gives `active-sync` a bead id in its first cell and gives the medium an empty one, so one instrument updates that bead's status and the other reports that no row names it. Measured on this repository: 0 disagreements over 259 planning documents and 32 353 lines, 12 over 610 markdown files and 106 740 lines, every one of them a lone `|` inside a diagram. The divergence is invisible on this arrangement, which is BDL-UX #240's condition.
    **Expected:** one reader. `split_table_row` spends `tables.cells_of`, or the component absorbs it — the two bodies answer one question and the question has one answer.
    **Held by:** `tests/test_two_readers_of_one_markdown_table.py`, `FINDING BDL-068.S6-1`, `xfail(strict=True)`. `TestThePackageHasTwoReadersOfOneRow` derives the population from the source, so a FOURTH pipe-split has to be classified by whoever adds it.
    **Related:** #213, #244, #259 (the three times a table boundary was read wrongly), #272 (the medium that spends both).
    **Bead:** `beadloom-5e8r` (re-measured live on 2026-10-20 by BDL-083 S3f, `beadloom-3jlv`)
    **measured_on:** 2026-10-20 9.0.0 (read in the code and by its strict xfails)

263. [2026-09-09] [MEDIUM] the codec sweep's vocabulary is a list of call names, so a decoding call it has never seen reads as no call at all

    **Severity:** medium (the instrument reports clean about a population it did not enter, which is the class it exists to prevent)
    **Command:** `uv run pytest tests/test_locale_independent_io.py tests/test_decode_handlers.py`
    **Context:** BDL-068 S6, `beadloom-0mdo.66`. The allocator writes its claim file through `os.open(O_CREAT | O_EXCL)` and then `os.fdopen(handle, "w", encoding="utf-8")`, which is the first `os.fdopen` in `src/beadloom`.
    **Measured:** the shared definition in `tests/decoding_calls.py` recognises a text-I/O call by NAME — `read_text`, `write_text`, `open`, `decode` and five `subprocess` entry points. `os.fdopen` is in none of them, so both instruments walked past a call that decodes: the codec sweep did not ask it to state an `encoding=`, and the handler ledger did not ask what a decode failure there would do. It happens to state its codec, so nothing is wrong today — which is exactly why it is worth recording, because the next one need not.
    **The same run found the opposite error and it is already fixed:** `os.open` was read AS a text open, because `called_name` returns `open` for `os.open(...)` and the module-name guard only knew `tarfile`, `zipfile` and friends. That produced a false positive in both instruments at once and is closed here by `DESCRIPTOR_OPENERS` — the same shape as the `CONTAINER_OPENERS` note above it, which its own comment says was found the same way, by a call this package had never made.
    **Why it is not closed with it:** the false positive is a fixed misreading of a known name; this is an unknown name, and the repair is a different one. A vocabulary of call names cannot be completed by adding to it — `io.TextIOWrapper`, `codecs.open` and `csv.reader` over a text handle are all outside it too. The honest fix is the one this project applies everywhere else: report the population the sweep could not classify, so a call it does not recognise arrives as *unresolved* rather than as absent.
    **Expected:** `tests/decoding_calls.py` states what it did NOT classify, and the two instruments report that count beside their verdicts.
    **Related:** #173 (unverifiable is not clean), and `beadloom-0mdo.64`, which found `CONTAINER_OPENERS` by rooting the sweep at `tests/`.
    **Bead:** `beadloom-262q` (re-measured live on 2026-10-20 by BDL-083 S3d, `beadloom-d9te`)
    **measured_on:** 2026-10-20 9.0.0

260. [2026-09-09] [MEDIUM] `ACTIVE.md` is a shared write, and the property that makes it impossible is one writer per file — not generation

    **Severity:** medium (a design answer, filed at the coordinator's request rather than as a defect)
    **Tracker:** `beadloom-l9ee` — `bd show` it; the recommendation and its measurements are there in full
    **Measured:** BDL-068's `ACTIVE.md` is 1382 lines of which **35** are table rows (2.5%); across all 58 `ACTIVE.md` files, 5601 lines and 4868 of prose (87%). **Every measured collision is in the prose**, so generating the bead-status table removes 2.5% of the file and 0% of the collisions.
    **The finding that matters:** routing incidents to *this file* is a lateral move. `BDL-UX-Issues.md` is a single 3016-line file every bead appends to — 20 commits on one branch across four epics — and it has already produced the same collision: commit `27db92b`, "the duplicate number is mine, renumbered to #254". That is #257 with a different filename.
    **Recommendation:** every genre gets **one writer per file** and the composed view is a consequence — one file per decision (ADR), one file per incident **numbered by allocation rather than by an author reading the last number**, rules in the already-composed role cores, status generated from the tracker. An ADR's expiry needs no new machinery: make the record a doc-code pair, which is the ROADMAP's standing decision-provenance idea.

    **ANSWERED 2026-09-09 by `beadloom-l9ee` (BDL-068 S6), and this entry's own recommendation is corrected on two points.** The numbers above were re-measured on today's tree and hold: 1427 lines and 35 table rows (2.5%); 58 files, 5646 lines, 4913 of prose (87.0%).

    **First correction — this entry measured the wrong region of the file.** It measured the TABLE, found 2.5%, and concluded that composition buys nothing. It never asked where in `ACTIVE.md` the collisions were. The `Progress` section of BDL-068's `ACTIVE.md` is lines 64–1122: **1059 of 1427 lines, 74.2% of the file**, and it is a per-BEAD append — one sub-bullet per bead under its slice's bullet, written by that bead's own agent. Both `ACTIVE.md` collisions are there. `beadloom-0mdo.63` acquired the merge slot with `--holder`, waited, and lost 43 lines of its `Progress` entry into a neighbour's commit (commit `4753c17`'s message states it); `.73` and `.65` each wrote a `Progress` bullet in S6 wave 4. So the writer unit in the file that collides is the bead, and one-writer-per-file has a shape here that the 2.5% measurement hid. **Not taken by this bead** — it is `active-table`'s surface, not this bead's derived axis — and it is the finding to route.

    **Second correction — `beadloom-0mdo.66` has answered the "lateral move" objection, so this entry's central claim about `BDL-UX-Issues.md` no longer holds.** The evidence it cited was one thing: commit `27db92b`, two agents allocating one number in one shared file. That number is now allocated by `os.open(O_CREAT | O_EXCL)` against a ledger directory, and the collision class it names is closed. Re-measured on this branch: the log took **17 commits, +248 / −4 lines** — near pure append with no repair commit — against `ACTIVE.md`'s **22 commits, +735 / −395**. Realised collisions by file across this epic: 3 in per-bead prose (2 `ACTIVE.md`, 1 a domain README) and 1 the log's number, now fixed. **Migrating the log's 241 entry bodies to one file each would have prevented 0 of the 4.** That is the same standard this entry used to reject options 3 and 4, applied to its own recommendation.

    **So the body migration is NOT taken, and the reason is stated rather than deferred.** It costs one commit rewriting every entry body and every cross-reference in a 3155-line file, and it buys, today, no measured collision. What protects an entry's body meanwhile is not the layout but the ledger: a claim is a separate file that a lost write cannot take with it, so `unwritten-claim` reports an entry whose body vanishes. That protection reaches exactly the entries at or above the ledger's floor — **6 of 241 today** — and the check now says so, which it did not (#267). The migration becomes worth its cost when a body collision is measured, or when the floor's coverage is the thing being relied on; neither is true today.

    **The ADR genre is NOT shipped, and neither is the `decision` doc kind — deliberately, on this entry's own condition.** The condition it states is right and is not optional: a decision record must be a doc-code pair so it can go stale, or it is this log in a different folder. The pairing is `doc-sync` and `graph` machinery — a new doc kind, indexed into `docs`, paired by `sync_check` — and this bead's derived axis is `issue-numbers` alone. Shipping the directory without the pairing is the regression this entry warned about, so neither half ships here. The decision itself is recorded where this project already records decisions and already checks them, which is `CONTEXT.md`'s table.

    **PARTLY FIXED, re-measured 2026-09-29.** Fixed: `beadloom-l9ee` closed with the issue-log
    claim corrected, and the ADR was deliberately not shipped. Remains: the per-bead `Progress`
    section of ACTIVE.md is still a shared write, and no bead in the tracker holds it.
    **Bead:** `beadloom-76fp` (re-measured live on 2026-10-20 by BDL-083 S3f, `beadloom-3jlv`)
    **measured_on:** 2026-10-20 9.0.0 (a design answer: read in the shipped role files)

257. [2026-09-08] [HIGH] `waves` derived two beads' scopes as disjoint while one document belonged to both, and the landing lock ordered the commits it could not order the edits of

    **Severity:** high (it is the guarantee the wave plan exists to give, and the one it was believed to give while the lock was believed broken)
    **Command:** `beadloom waves`, `bd merge-slot`
    **Tracker:** to be attached to `beadloom-en0x`'s successor work; routed to S6
    **Context:** BDL-068 S6 wave 2. `beadloom-0mdo.37` and `beadloom-0mdo.68` ran concurrently on a plan `waves` reported as **0 serialisations**, and both edited `docs/domains/application/README.md`. `.37` committed the file whole in `fe02a46`, so `.68`'s hunk — the Gate's fourth silence — landed inside `.37`'s commit. Reported by `.68` unprompted.
    **The sentence that matters, in the finding agent's own words:** *"This is the guarantee the landing lock does not give — it ordered the commits, and nothing ordered the edits."* The content is correct and in the tree; the attribution is not.
    **Why it is not #232 again:** #232 was `waves` planning from an **authored** `refs:` line, and `beadloom-en0x` closed it — the scope is derived now. This is the derived scope being **narrower than the change**: `waves` resolves a bead to the nodes and files its *code* occupies, and a domain README belongs to a node whose code neither bead touched. So two beads can hold disjoint code scopes and one shared document, and the plan says 0 serialisations truthfully about the wrong population.
    **It is sharper than it looks because of what else moved this week.** BDL-UX #194 and #237 were withdrawn on 2026-09-04 when the merge slot turned out to work: `acquire` refuses a held slot at rc 1. So the project spent three epics believing the lock was broken and the scopes sound, and both beliefs were inverted — the lock works and orders commits; the scopes are sound about code and silent about documents.
    **Expected:** the derived scope reaches the documents a node owns, or the plan says which population it compared and which it did not. `beadloom waves` already prints four shared media it cannot decide by code independence; a fifth line naming the documents two beads share would be the same shape. Do not answer it by widening `refs:` — that is the authored scope #232 was filed against.

    **PARTLY FIXED, re-measured 2026-09-29.** Fixed: `waves` states a `focus-document` medium
    (`application/waves/media.py`, `beadloom-0mdo.75`). Remains: the measured case, a document
    owned by an ancestor node (`docs/domains/application/README.md`), is reached by neither
    ownership nor the medium, as `media.py`'s own docstring says, and no line names the documents
    two beads share.
    **Bead:** `beadloom-velh` (re-measured live on 2026-10-20 by BDL-083 S3f, `beadloom-3jlv`)
    **measured_on:** 2026-10-20 9.0.0

246. [2026-09-04] [MEDIUM] a declared mutation target that no run ever covers passes every green Gate, and the one command that would say so is silenced by the flag its only caller passes

    **Severity:** medium (a declaration the Gate reports as satisfied while nothing measures it — a phantom gate with a name on it, in the feature built to remove phantom gates)
    **Command:** `beadloom ci`, `beadloom mutation --only`
    **Tracker:** `beadloom-0mdo.45`, routed to S6
    **Context:** BDL-068 S4's fix cycle. Measured on this repository, which is the one that shipped the feature: `doc_quality.py` and `doc_shape.py` were declared in `mutation.targets` in S3 and no run had covered either of them when this was written on 2026-09-04.
    **Issue:** three separate settings must agree before a declared target is measured, and Beadloom can see only one of them. `beadloom ci` calls `check_mutation_scope` — could a mutant run at this path — and never `report_mutation_score` — did one — because a score needs a stats file the tree does not carry. So a target declared and never measured passes every Gate this project has ever taken. The command that does report it, `beadloom mutation`, has `--only`, which prints the targets a run did not cover as "not judged by this run" rather than as `mutation-target-unmeasured`; the only caller in this repository is the nightly job, and it passed exactly the `--only` that suppressed the finding for those two targets.
    **Why the tool cannot simply check it:** whether a runner will mutate a path lives in the runner's own configuration — `[tool.mutmut] only_mutate` here — and reading that would make Beadloom own the runner, which CONTEXT Q5 declines. This repository's fix is therefore a repository test (`tests/test_mutation_runner_scope.py` now asserts both inclusions), and an adopter has nothing equivalent.
    **Expected:** what the product CAN check without owning a runner is whether it has ever seen a score for a declared target. `beadloom mutation --stats` could record the run it just judged — targets, score, tool, room, timestamp — under `.beadloom/`, and the Gate could then report a declared target whose last measurement is absent, or older than a stated age. That turns "declared" into "declared and measured on <date>", which is the distinction the feature exists to make and currently cannot.
    **Note:** `--only` itself is not the defect. A run that covers one slice of a larger scope is the normal state and saying so is right. The defect is that "this run did not cover it" and "no run has ever covered it" are printed as the same sentence.

    **PARTLY FIXED, re-measured 2026-09-29.** Fixed: `mutation.yml` passes no `--only`. The weekly
    sample passes all 15 declared targets as `--target`, a hand-copied list, and per-change runs
    use `--changed-since`. Remains: the Gate calls only `check_mutation_scope`, which asks whether
    a mutant could run, and nothing records when a target was last measured. No bead owns this
    half.
    **Bead:** `beadloom-58yp` (re-measured live on 2026-10-20 by BDL-083 S3a, `beadloom-k6f1`)
    **measured_on:** 2026-10-20 9.0.0 (read in the code and --help; no mutation run)

242. [2026-09-04] [LOW] the launch context a subagent receives carries a `git status` snapshot that is stale by construction, and one agent published from it

    **Severity:** low (recoverable, and it was recovered) — but it produced a withdrawn public sentence, which is the outcome this project spends the most effort avoiding
    **Command:** none — the agent harness's launch context
    **Context:** BDL-068 S4. Every subagent's launch context opens with a `git status` block captured when the SESSION started, not when the agent did. `beadloom-0mdo.34` measured its own: the block described branch `features/BDL-067` at `6fb5093` with three modified `src/` files, against a tree that was actually `features/BDL-068` at `3ec1db2` with none. Twenty-eight commits and five waves of drift.
    **Issue:** `beadloom-en0x` described the room its combined-tree verdict was taken in using that block instead of re-deriving the state, published the sentence, then caught it and withdrew it in `f45dd62`. The block is labelled as a snapshot, which is honest; what it is not is inert, because it sits where an agent looks first and reads like current state.
    **Why it belongs in this log rather than being shrugged off:** it is the same shape as everything else in BDL-068 — a fact that was true when it was written, presented without the reader being able to tell how stale it is. The difference is that the agent caught its own instance, which is what the flow is supposed to produce.
    **Expected, and it is ours to do rather than the harness's:** the role protocol says a tree fact is DERIVED at the moment it is stated, never read from launch context. `beadloom-0mdo.27`'s duty mechanism can carry that as a declared duty, which makes it checkable rather than remembered. Routed as a note on the S6 slice, not as its own bead.
    **Bead:** `beadloom-f3gl` (re-measured live on 2026-10-20 by BDL-083 S3f, `beadloom-3jlv`)
    **measured_on:** 2026-10-20 9.0.0

232. [2026-09-03] [MEDIUM] `waves` plans from an authored `refs:` line, so two beads editing one document read as independent

    **Severity:** medium
    **Tracker:** `beadloom-en0x`
    **Issue:** `beadloom-0mdo.21` and `.26` both edited `docs/services/cli.md` concurrently; `waves` reported 0 findings. The graph knows the file — it is the `cli` node's spec — but `waves` compares the `refs:` each bead DECLARES, and both were authored from the CODE each would touch. The planner's input is authored while everything else BDL-068 built is derived.
    **Detail:** the full measurement, the reproduction and the fix shape are on the bead — `bd show beadloom-en0x`. This entry exists so the number is allocated and the finding is findable; the tracker is the source of truth for its text.

    **PARTLY FIXED, re-measured 2026-09-29.** Fixed: `beadloom-en0x` compares each declaration
    against the recorded `## Axes` (`unguarded_axis`, `declared_outside_the_axes`), and the
    `focus-document` and `graph-files` media name shared documents (#257, #261, #265). Remains: a
    bead's scope is still an authored `refs:` line, and a node's spec document is part of no
    bead's scope.
    **Bead:** `beadloom-velh` (re-measured live on 2026-10-20 by BDL-083 S3f, `beadloom-3jlv`)
    **measured_on:** 2026-10-20 9.0.0

230. [2026-09-03] [MEDIUM] a branch whose name carries a suffix after the work-item key names no work item

    **Severity:** medium
    **Tracker:** `beadloom-bdnv`
    **Issue:** On `features/BDL-068-S2S3` the brief's work-item channel reads NOT INSPECTED while the reviewer was reading RFC.md and CONTEXT.md from that very folder. `declared_scope.py` matches a segment that EQUALS a key; it should match one that BEGINS WITH it, longest key wins. The coordinator's branch naming exposed it; the defect is real for any adopter whose branch names carry a suffix.
    **Detail:** the full measurement, the reproduction and the fix shape are on the bead — `bd show beadloom-bdnv`. This entry exists so the number is allocated and the finding is findable; the tracker is the source of truth for its text.
    **Bead:** `beadloom-bdnv` (re-measured live on 2026-10-20 by BDL-083 S3f, `beadloom-3jlv`)
    **measured_on:** 2026-10-20 9.0.0

229. [2026-09-03] [MEDIUM] the brief sends the reviewer to the tracker export and does not name it as a channel

    **Severity:** medium
    **Tracker:** `beadloom-qil0`
    **Issue:** `git diff main...HEAD -- .beads/issues.jsonl` adds 16 record lines carrying 30 author comments and 81,270 characters, and the brief's own change inventory lists that file and tells the reviewer to read it. `models.py:170` asserted that a reviewer seeing `0 withheld` learns the author wrote nothing; on that run it was false by 31,544 characters.
    **Detail:** the full measurement, the reproduction and the fix shape are on the bead — `bd show beadloom-qil0`. This entry exists so the number is allocated and the finding is findable; the tracker is the source of truth for its text.
    **Bead:** `beadloom-qil0` (re-measured live on 2026-10-20 by BDL-083 S3f, `beadloom-3jlv`)
    **measured_on:** 2026-10-20 9.0.0

225. [2026-09-03] [HIGH] `impact` under-reports on `src/<one package>` beside code outside src/

    **Severity:** high
    **Tracker:** `beadloom-f7kb`
    **Issue:** The narrowing gap is compared against `src/<package>` rather than against the project, so Python outside `src/` is swept by nothing and declared by nothing, with `callers.resolved` and `co_writers.resolved` both True over a demonstrably partial answer. The commonest Python layout there is. Found by the S1 re-review with a red proof in the layout matrix's own form.
    **Detail:** the full measurement, the reproduction and the fix shape are on the bead — `bd show beadloom-f7kb`. This entry exists so the number is allocated and the finding is findable; the tracker is the source of truth for its text.
    **Bead:** `beadloom-f7kb` (re-measured live on 2026-10-20 by BDL-083 S3d, `beadloom-d9te`)
    **measured_on:** 2026-10-20 9.0.0

224. [2026-09-02] [HIGH] a new test file landing on an existing path deletes its scenarios and the suite goes GREEN over the wreckage

    **Severity:** high
    **Tracker:** `beadloom-hdky`
    **Issue:** `beadloom-0mdo.6` overwrote two of BDL-061 S6's acceptance files. Deleting scenarios REMOVES tests rather than failing them: 8026 baseline, 8087 after, +61 where 63 were added. `git status` showing ` M` where `??` was expected is the only thing that reports it; `scenario-coverage` cannot see that a file which held four scenarios now holds nine different ones.
    **Detail:** the full measurement, the reproduction and the fix shape are on the bead — `bd show beadloom-hdky`. This entry exists so the number is allocated and the finding is findable; the tracker is the source of truth for its text.
    **Bead:** `beadloom-hdky` (re-measured live on 2026-10-20 by BDL-083 S3f, `beadloom-3jlv`)
    **measured_on:** 2026-10-20 9.0.0

223. [2026-09-02] [LOW] 102 planning documents depart from the shape their peers keep

    **Severity:** low
    **Tracker:** `beadloom-l27n`
    **Issue:** Measured when the section checks were wired: missing-section 102 over 256 read, under `doc_shape`'s majority policy; a non-peer-relative policy over the same requirement gives 767. The 102 are the archive — old RFCs with no `## Overview`, old PRDs with no `## Impact`. Reported rather than suppressed by owner decision.
    **Detail:** the full measurement, the reproduction and the fix shape are on the bead — `bd show beadloom-l27n`. This entry exists so the number is allocated and the finding is findable; the tracker is the source of truth for its text.
    **Bead:** `beadloom-l27n` (re-measured live on 2026-10-20 by BDL-083 S3b, `beadloom-wvcc`; the owner's ruling is asked in PLAN.md, "S3 — rulings put to the owner")
    **measured_on:** 2026-10-20 9.0.0
    **Ruled 2026-10-20 by the owner** (BDL-083 S4 step 0, `beadloom-ba9w.28`): the dated cut-off, recorded as a declared stand-down in the flow-suppression shape: documents before the date are exempt by a dated stand-down with its reason, and the Gate's count falls to the documents written since (`beadloom-l27n`).

222. [2026-09-02] [LOW] The independent cross-check states and computes an attribution rule the implementation stopped using

    **Severity:** low (it cannot fail against the regression it was written to catch, and it will one day fail against a correct implementation)
    **Command:** `uv run pytest tests/test_init_one_table_over_every_axis.py`
    **Context:** found by the ninth review pass of BDL-067 (`beadloom-e8s4.28`), filed rather than fixed under the epic's stop rule.
    **Issue:** invariant 3 of that module reads "the bug-report request appears exactly where THIS run wrote both the rules and the graph FILE the failing node came from". That was the key until BDL-067 `.24`; the shipped key is `_this_run_wrote_the_node_that_fails`, read at the NODE grain. `RunOutcome.corner` still computes the file-grain answer, under a docstring saying the case fails when the report and the tree disagree.
    **Measured:** over all ten red runs the table performs, both grains computed side by side, they AGREE in every cell. The agreement is a consequence of the ARRANGEMENTS, not of the rules: since `.21`, `generate_skeletons` annotates every node on disk, so a cell that rewrites `legacy.yml` also rewrites the failing node's own entry. The one tree where the two rules diverge — the file moves for a SIBLING while the failing node does not — is the tree the eighth review measured, and no cell of this table builds it.
    **Expected:** either compute the corner at the node grain here too (the module already digests `.beadloom/_graph/` before and after, so a `{ref_id: node}` digest is the same walk), or keep the file grain as a deliberately coarser instrument and SAY so — rename `wrote_the_failing_graph_file`, correct invariant 3 to name the node, and add one case asserting that the two grains coincide on this table, so the day they stop coinciding is the day it is noticed.
    **Why it is not merge-blocking:** the divergence tree is covered by two sibling classes, `TestTheGraphHalfIsAskedOfTheNodeAndNotOfTheFile` and `TestEachSentenceSpeaksAtTheGrainItsKeyIsReadAt`, which build it and would go red.
    **Tracker:** `beadloom-tgo8`.
    **Bead:** `beadloom-tgo8` (re-measured live on 2026-10-20 by BDL-083 S3c, `beadloom-al1i`)
    **measured_on:** 2026-10-20 9.0.0

221. [2026-09-02] [MEDIUM] Attribution keys on the whole node, so annotating a node makes its neighbour's failure read as ours

    **Severity:** medium (it asks an adopter for a bug report about a writer that did not run, on an ordinary tree shape)
    **Command:** `beadloom init --bootstrap` on a project carrying an inherited `.beadloom/_graph/legacy.yml`
    **Context:** the open question of BDL-067 `.24`, answered NO by the eighth review (`beadloom-e8s4.26`) and re-planned out on the reviewer's own recommendation.
    **Issue:** "is a node whose `docs:` field this run wrote a node this run wrote?" — not for this instrument. The instrument exists to answer whether this run produced the property that makes the node FAIL, and the failing rule reads `kind` and `part_of` edges. `docs:` is not a field the finding's rule can see, so answering yes attributes to Beadloom a failure Beadloom did not cause.
    **Measured:** an inherited `legacy.yml` holding ONE undocumented orphan still prints `(True, True)` — "This is a defect in Beadloom's bootstrap rather than in your project — please report it" — about a node no writer in this run produced. Single-node inherited graph files are at least as ordinary as the two-node case BDL-067 `.24` did close.
    **Expected:** key the node sample on a RULE-RELEVANT PROJECTION of the node, DERIVED rather than hand-listed — digest the node restricted to the fields the rule engine can read, taken from `graph/rules/loader.py`'s own authoring surface. A `docs:`-only annotation is then not a change the failing rule can see, while a `kind`, `source` or edge rewrite still reads as ours, so the created-or-CHANGED error direction is preserved rather than traded away. **Not** an exemption for a `docs:`-only diff: a filter over one named field goes stale the next time the block gains a writer.
    **Precedent:** `test_every_authoring_key_the_loader_accepts_has_a_type` holds `_detect_rule_type` to `graph.rules.loader.AUTHORING_KEYS`, so a rule dimension added later widens the projection by the same act.
    **Tracker:** `beadloom-0mb5`.
    **Bead:** `beadloom-0mb5` (re-measured live on 2026-10-20 by BDL-083 S3c, `beadloom-al1i`)
    **measured_on:** 2026-10-20 9.0.0

220. [2026-09-02] [HIGH] `init` still tracebacks on a graph file it cannot handle — N readers across four domains, each with its own policy

    **Severity:** high (a hand-edited or truncated file under `.beadloom/_graph/` makes the first command an adopter runs print a Python traceback instead of a message)
    **Command:** `beadloom init --bootstrap`, `beadloom init --import DIR`, `beadloom init` (all three wizard modes)
    **Context:** measured by BDL-067 `.24` after its own fix and widened by `.25`. **Pinned, not fixed** — it predates BDL-067 and BDL-067 did not close it.
    **What IS fixed:** the four readers of `.beadloom/_graph/*.yml` under `onboarding/` and in `setup.py` now share one skip policy (`onboarding/graph_files.py::each_graph_file`), so the traceback BDL-067 `.21` introduced in `doc_generator._load_graph_from_yaml` is gone.
    **What is NOT, measured over `init`'s own eight (entry point x mode) cells crossed with three shapes of a hand-edited `.beadloom/_graph/legacy.yml` — 24 runs, of which 15 reach the file and all 15 traceback:**

    ```
    a file that does not parse   -> yaml.parser.ParserError  application/reindex/indexing.read_declared_docs
    a top-level list             -> AttributeError           same reader (parses fine, dies on data.get)
    added: 2026-09-02            -> TypeError                graph/loader.load_graph (json.dumps, no default)
    ```

    **Issue:** N readers of the adopter's graph directory across four domains, each with its own answer to "what if this file does not parse". BDL-067 consolidated the four inside `onboarding` and could not reach the rest without crossing domain boundaries mid-fix-cycle. `graph/loader.py:186`, `graph/diff.py:220`, `reindex/change_detection.py:89` and `services/commands/index_ops.py:235` walk the same directory. The date shape is the reason a fix scoped to "unreadable YAML" would close two thirds of the class and no more: that file parses, and every reader `init` owns yields it happily.
    **Branch coverage, and why it adds nothing to the diagnosis:** `--yes` tracebacks on no shape, and not because a guard works — `non_interactive_init` returns `skipped` when `.beadloom/` already exists, and `--force` deletes the directory first. Every branch that reads the tree reaches the same two unguarded readers, which is why this is one decision and not four.
    **Expected:** decide once what every reader of a graph file does with one it cannot handle, then apply it. **Needs `/task-init`** — the same shape as #218, and for the same reason it is not a fix cycle.
    **Pinned, not silent:** `tests/test_graph_files_are_read_under_one_policy.py` asserts BOTH halves — the fixed frame is gone AND the second one is still there — so it fails the day somebody closes `indexing.py`, and no future reader of this repository can take "init no longer tracebacks" as true.
    **Tracker:** `beadloom-l22o`.

    **PARTLY FIXED, re-measured 2026-09-29.** Fixed: `beadloom-4ad3` (BDL-069) routed
    `read_declared_docs` through `each_graph_file`, so an unparseable graph file and a top-level
    list now finish at exit 0. Remains: a date scalar (`added: <date>`) still raises `TypeError`
    in `graph/loader.load_graph`, and `tests/test_graph_files_are_read_under_one_policy.py` pins
    that residue.
    **Bead:** `beadloom-l22o` (re-measured live on 2026-10-20 by BDL-083 S3d, `beadloom-d9te`)
    **measured_on:** 2026-10-20 9.0.0

218. [2026-09-02] [HIGH] `init` holds three hand-written step sequences and no artifact states what the sequence is

    **Severity:** high (it is the class the seventh review pass found after six passes of fixing its instances one symbol at a time)
    **Command:** `beadloom init` (all four entry points)
    **Context:** re-planned out of BDL-067 by owner decision on the seventh review's diagnosis. **Needs `/task-init` and an RFC before any code** — the fix changes `init`'s control flow, and appending it as cycle 8 of a bug fix is what the re-plan rule ranked P0 in the ROADMAP exists to prevent.
    **Issue, quoted from `beadloom-e8s4.23`:** "Every instrument this epic has built ranges over ONE symbol's callers. Nothing ranges over one entry point's STEPS. `init` holds three hand-written step sequences — the `--bootstrap` branch inline in `setup.py`, `non_interactive_init`, `interactive_init` — and no artifact states what the sequence is. So the next divergence was a step that two sequences run and the third does not, and a step that runs once over one writer's output and is never revisited."
    **Three measured instances:** `auto_link_docs` is run by two of the three sequences, so doc-sync is off on the third; `generate_rules` is a second whole-graph artifact rendered from ONE writer's node list; and `--bootstrap` honours neither the existing-`.beadloom/` check nor `--force`, unlike `--yes`, so it re-bootstraps over an existing graph silently.
    **Expected:** declare what `init`'s sequence IS — one artifact the entry points share, or derive from — rather than fixing the sequences one divergence at a time.
    **Evidence that iteration had stopped paying:** majors per review pass on BDL-067 ran 2, 1, 1, 3, 4, 3, 5, 2, 2.
    **Tracker:** `beadloom-6i5q`.
    **Bead:** `beadloom-6i5q` (re-measured live on 2026-10-20 by BDL-083 S3d, `beadloom-d9te`)
    **measured_on:** 2026-10-20 9.0.0

217. [2026-09-02] [MEDIUM] An earlier `init --mode import` leaves domains that no later run will parent

    **Severity:** medium (the report is honest about it, and the adopter still has a manual repair with no reminder)
    **Command:** `beadloom init --yes --mode import`, then `beadloom init --bootstrap` on the same tree
    **Context:** found and named by BDL-067 `.17` as its own stated limit, reported rather than absorbed.
    **Issue:** `.17` made the verdict tree-level, which removed the REASON for the `--mode import` carve-out rather than the check. It does not parent the nodes an EARLIER import run already left in `imported.yml`. So the sequence the fifth review measured is narrowed, not closed: an import-only run followed later by a bootstrap still meets domain nodes that no run of this command parented. The report now names them honestly — it prints "the graph already in `.beadloom/_graph/`" and asks for no bug report — and the graph is still one the adopter repairs by hand.
    **Why `.17` stopped there:** making the bootstrap parent nodes it did not write means REWRITING A GRAPH FILE THE ADOPTER MAY HAVE AUTHORED. Every other fix in BDL-067 constrains what Beadloom writes about its own output; this one would have Beadloom edit an existing graph on the adopter's disk.
    **Expected — a decision, before any code:** (a) parent the orphans on a later run, which is structurally complete and edits a file the adopter may own; (b) report them and stop, which is honest and leaves a manual repair with no reminder; or (c) parent only nodes carrying provenance that Beadloom wrote them, which needs provenance the graph does not record today.
    **Tracker:** `beadloom-gv0z`.
    **Bead:** `beadloom-gv0z` (re-measured live on 2026-10-20 by BDL-083 S3d, `beadloom-d9te`)
    **measured_on:** 2026-10-20 9.0.0
    **Ruled 2026-10-20 by the owner** (BDL-083 S4 step 0, `beadloom-ba9w.28`): option (b): `init --bootstrap` reports the orphaned domains and stops, with #363's fix (`beadloom-dw74`) as the reminder (`beadloom-gv0z`).

215. [2026-09-01] [MEDIUM] The Gate reports an index problem as a rules configuration error

    **Severity:** medium (the headline names a file that is fine, the detail names the real cause, and the adopter reads the headline)
    **Command:** `beadloom ci --no-reindex`
    **Context:** found by the `beadloom-e8s4.12` sweep during BDL-067, on a scratch adopter with a **valid** `rules.yml` and no index.
    **Measured:**

    ```
    beadloom ci --no-reindex  ->  lint FAIL: rules configuration error
                                  (the same run's `why` carries `index not found at ...`)
    ```

    **Issue:** `application/gate.py:242-248` stamps `summary=RULES_CONFIG_ERROR` on **all three** `LintError` raise sites in `graph/linter.py`, and two of them are index problems rather than rules problems. The same prose appears in `src/beadloom/application/gate.py:61`, `docs/domains/application/README.md` and `docs/domains/application/features/ci-gate/SPEC.md:23` — the wrong summary is **documented as the behaviour**, which is how it survived review.
    **Expected:** the summary names what actually failed. Either distinguish the rules-parse raise site from the index raise sites in `graph/linter.py`, or derive the summary from the raise instead of stamping one constant on all three. The two documents are corrected in the same change; they currently certify the defect.
    **Why it is recorded as a class and not a typo:** BDL-067 found three instances of *a user-facing message asserting a fact the code knows to be false* — a comment counting monkeypatch bindings and calling them branches (#192 fix cycle 1), a message blaming Beadloom for the adopter's own rules (cycle 2), a withdrawal claiming a rule failed where none was evaluated (cycle 3). Each arrived the same way: careful reasoning about one shape, not carried across to the neighbouring shape. This is the fourth, one layer up, in the Gate every adopter runs. Three reviews found three of them and each was found only after the previous was fixed, which says the sweep is the deliverable and the individual fix is not.
    **Tracker:** `beadloom-uz8x`. Filed separately from BDL-067 by the same reasoning the owner applied to #214: a different defect on a different surface, deserving its own measurement.
    **Bead:** `beadloom-uz8x` (re-measured live on 2026-10-20 by BDL-083 S3d, `beadloom-d9te`)
    **measured_on:** 2026-10-20 9.0.0

210. [2026-08-27] [MEDIUM] `active-sync` resolves no row when a bead id is written as a Markdown code span, and blames the id

    **Severity:** medium (the reconcile exists so ACTIVE.md cannot drift from the tracker by hand; where it is inert, the drift it prevents is exactly what happens)
    **Command:** `beadloom active-sync [--check]`
    **Context:** found by `beadloom-viaj.8` while bringing BDL-062's own ACTIVE.md current before the 3.0.1 tag. The table said three closed beads were `blocked` and did not list `.10`, `.12` or `.13` at all — the drift the reconcile was built to stop, in the epic that shipped it.

    `_reconcile_one` passes `cells[0]` to `resolve_row_bead_id` verbatim, and `split_table_row` strips whitespace only. A bead id written as `` `beadloom-viaj.1` `` therefore arrives with its backticks and matches neither `bd_statuses` nor `_SHORT_ID`:

    ```
    resolve_row_bead_id("beadloom-viaj.1",   {...})  -> ('beadloom-viaj.1', None)
    resolve_row_bead_id("`beadloom-viaj.1`", {...})  -> (None, 'is not a bead id in either form')
    ```

    **Measured across this repository: of 29 ACTIVE tables carrying rows, 13 resolve NONE.** BDL-061's table resolves 81 of 84 because it writes `.1` bare; BDL-062's resolved 0 of 12 because it writes `` `.1` ``. The shipped template (`commands/templates.md.txt`) writes `BEAD-01` bare, so a project that never edits the template is unaffected — which is why this survived: it bites the house style, not the scaffold.

    **The message is the second half of the defect.** It says the cell *is not a bead id*, which sends the reader to the tracker. The cause is formatting, and the message can see the backticks it is complaining about.

    **Fix mode exits 0 while doing nothing.** `--check` returns 1 on drift, but plain `active-sync` — the form the pre-commit hook runs — returns 0 whether it reconciled 15 rows or 0, so a table that resolves nothing is indistinguishable at the hook from a table that was already coherent. Same shape as BDL-062's own subject one layer out: *unchecked is not clean, and the checker must say which.*

    **Expected:** strip a surrounding code span before resolving (one `strip("`")` on the cell); when a cell resolves only after stripping, say so rather than reporting it as an unknown id; and make a run that resolved zero of N rows reachable at the hook rather than reported at exit 0.

    **Workaround, applied to BDL-062's ACTIVE.md here:** write bead ids bare in the first column. Measured after the change: `resolved 15 of 15 row(s)`, 15 rows updated to the tracker's statuses.

    **PARTLY FIXED, re-measured 2026-09-29.** Fixed by `beadloom-0mdo.54`: a bead id in a code
    span resolves (`application/active_table/row_ids.py`), unresolved rows are classified by
    shape, and `active-sync --check` exits 1 on an inert run. Remains: fix mode, the form the hook
    runs, prints `resolved NONE` and exits 0, and the hook keeps only `withheld:` lines, so an
    inert table is still invisible at the hook.
    **Bead:** `beadloom-weh1` (re-measured live on 2026-10-20 by BDL-083 S3f, `beadloom-3jlv`)
    **measured_on:** 2026-10-20 9.0.0

209. [2026-08-27] [HIGH] `docs audit` verifies nothing in a non-English document and counts it as scanned anyway

    **Severity:** high (for an adopter who documents in their own language the fact check is inert, and nothing says so)
    **Context:** found while syncing README.md to the rewritten README.ru.md. The English README went RED on a keyword collision (#205) while the Russian one carrying the same true sentence stayed green. That asymmetry was the clue.

    **Measured** with the shipped `DocScanner` on both halves of one translation pair:

    ```
    README.md      fact mentions found: 1   {'mcp_tool_count': 1}
    README.ru.md   fact mentions found: 0   {}
    ```

    **AMENDED 2026-08-27, and the amendment narrows the claim I filed.** The BDL-064 writer measured what actually binds and I confirmed it: a **Latin-script** keyword reaches through Russian prose. `Сервер MCP отдаёт 18 инструментов` yields `mcp_tool_count=18`, and `_VERSION_RE` is language-independent — it had been catching the guides' `2.0.0` all along. So the audit is **not** blind to a non-English document. What is dead there is the English-*word* half of the table: `tool`, `rule`, `node`, `command`, `language`, `edge`, `test`.

    The measurement that produced the original filing — 0 mentions in `README.ru.md` — was true of that file and does not generalise the way I wrote it. A page that names a Latin-script term near its number is checked; a page that does not, is not, and the difference is invisible to the reader. That is still worth fixing, and it is a smaller and more precise defect than "verifies nothing".

    `DocScanner.FACT_KEYWORDS` is English by construction — `["MCP", "tool", "server tool"]`, `["rule type", "rule kind", "rule"]`, `["language", "lang", "programming language"]` and so on. A document written in any other language contains none of those tokens near its numbers, so no claim is ever extracted from it.

    **The document is not excluded.** It matches the `*.md` glob, enters the scan surface, and is counted among the files scanned. It simply yields nothing. So the audit's own summary — `20 mention(s) fresh` — is true and says nothing about the half of this repository's front page that cannot be checked at all.

    Every number in `README.ru.md` is therefore unverified: 18 MCP tools, under 2K tokens, 12 authoring keys, three documentation spaces. They are correct today because a person kept them correct.

    **Same class as the rest of BDL-062**, one layer out: a population that cannot be checked, reported in a shape indistinguishable from one that was. And it is worse for adopters than for us, because `.beadloom/flow.yml` already carries a `language:` key for flow documents while the audit has no notion of language at all.

    **Fix candidates.** (a) Per-language keyword tables, selected by a declared document language — the most work, the only one that actually checks. (b) Report the gap: a scanned document from which zero claims were extracted is named, so `N mention(s) fresh` can never stand in for a document nothing read. (c) Both. Candidate (b) alone is cheap and would have surfaced this years earlier, which is an argument for doing it first regardless.

    Related: #205 (keyword-proximity collisions), #206 (SPEC files excluded outright), BDL-063 (style checks for reader-facing docs, where the same language question returns).
    **Bead:** `beadloom-ajyq` (re-measured live on 2026-10-20 by BDL-083 S3b, `beadloom-wvcc`)
    **measured_on:** 2026-10-20 9.0.0

208. [2026-08-26] [LOW] A module docstring can describe code that no longer exists, and nothing in this project can see it

    **Severity:** low individually; the point is that the class has no checker at all
    **Context:** `beadloom-viaj.11`, which fixed one instance and named two more it could not fix by the same method.

    **The inversion worth recording.** `doc_area.py`'s module docstring described `_common_prefix`, a function `.9` had deleted the same morning — while `docs/domains/graph/README.md:117` described the replacement `_source_root` **correctly**. The document was current and the code's own docstring was stale. This project's entire thesis is the other way round.

    **Why no check catches it:** a docstring is not a doc pair. It lives inside the file whose hash defines the pair's freshness, so **a file is always fresh with respect to itself.** `sync-check` cannot ever see this class, by construction rather than by omission.

    `.11` swept all **11** modules under `graph/rules/`, resolving the **32** symbols their docstrings name, and found 0 further dead *references* — now pinned by `tests/test_rules_docstring_references.py`. Two false hits are worth knowing for anyone building the same checker: in that package `` `__init__` `` names a module file rather than a symbol, and `FactSet.not_applicable` is a real dataclass field that `hasattr` cannot see, because `field(default_factory=…)` leaves no class attribute behind. A naive checker reports a live field as dead.

    **But the name-resolution sweep is the weaker half, and two findings prove it.** Found by reading, naming no dead symbol, catchable by nothing:

    - `graph/rules/evaluators.py` — its docstring claims it produces violations *"for every rule kind except cycles"*. False since `doc_area`, `summary_facts` and `scenario_coverage` moved into their own modules.
    - `graph/rules/__init__.py` — lists **4** submodules of **11**, a historical BDL-059 S3 list.

    Both left unfixed as out of scope for a docstring bead. They are the residue: a symbol-resolving checker finds *deleted names*, and prose goes stale without ever naming one.
    **Bead:** `beadloom-aiha` (re-measured live on 2026-10-20 by BDL-083 S3b, `beadloom-wvcc`)
    **measured_on:** 2026-10-20 9.0.0 (read in the code)
    **Ruled 2026-10-20 by the owner** (BDL-083 S4 step 0, `beadloom-ba9w.28`): `beadloom-aiha` fixes the two docstrings, and the class, prose that names no dead symbol, is Won't fix, because no mechanical check finds prose that names nothing.

206. [2026-08-26] [MEDIUM] `docs/**/features/*/SPEC.md` is excluded from `docs audit` outright, so declared facts drift freely there

    **Severity:** medium (SPECs are where a node's contract is written, and they are the one doc class nothing fact-checks)
    **Context:** `.7` swept 97 documents and found what `.4`'s narrower sweep could not reach.

    `scanner._EXCLUDE_PATTERNS` drops `docs/**/features/*/SPEC.md` and `docs/**/features/**/SPEC.md` from the audit's surface entirely. Consequence, measured by `.7`: **three forward references to `3.0.1`** — a release that did not exist — survived in SPEC files, the same defect `.4` had removed from `doc-sync/README.md:95` hours earlier. It removed the instance it could see.

    Also found in the same sweep: stale gate step lists in **eight** files, one naming a `coverage-lint` step that does not exist.

    The exclusion is presumably deliberate (SPECs are generated skeletons in some projects). But "excluded" and "verified" print the same way in the coverage report, which is this feature's whole subject one level up. At minimum the audit should name the class it does not read.

    **PARTLY FIXED, re-measured 2026-09-29.** Fixed: the audit names what it did not read. It
    prints `74 document(s) scanned, 52 not read`, and `--verbose` and `--json` name each SPEC with
    its built-in exclude pattern (f2e9d202, BDL-061 S2b). Remains: `docs/**/features/*/SPEC.md` is
    still excluded, so facts in SPECs drift unchecked, and whether to read them is undecided.
    **Bead:** `beadloom-ik18` (re-measured live on 2026-10-20 by BDL-083 S3b, `beadloom-wvcc`)
    **measured_on:** 2026-10-20 9.0.0
    **Ruled 2026-10-20 by the owner** (BDL-083 S4 step 0, `beadloom-ba9w.28`): docs audit reads the feature SPECs after `beadloom-y3qu` (#301, #205) and `beadloom-6nk6` (#190) land, recorded as dependencies of `beadloom-ik18`; until then the exclusion stays, named in the audit's output.

205. [2026-08-26] [MEDIUM] Writing a factually correct number can manufacture a false stale fact — keyword binding collides across senses

    **Severity:** medium (it punishes correcting documentation, which is the behaviour the tool exists to encourage)
    **Context:** `.7` hit this twice while fixing counts the reviewer had asked it to fix. `beadloom ci` went rc 1 on both.

    ```
    "supports 11 languages"          -> binds to language_count  = 1   (languages the PROJECT is written in)
    "Rules support 12 authoring keys" -> binds to rule_type_count = 15  (COUNT(*) FROM rules)
    ```

    Both sentences are true. Neither number is what the bound fact computes. The parser breadth of the code indexer is not "the languages this project is written in"; the count of authoring keys is not the count of rules.

    Note the near-miss that shows how fine the edge is: `architecture.md:133` uses the phrase "authoring keys" **safely**, because no `rule` token falls inside the five-word proximity window. The same phrase 254 lines later is unsafe. Whether a true sentence trips the audit depends on a neighbouring word.

    This is the general form of #193 (`framework_count`: web frameworks parsed vs nodes declaring a test framework) and #202 (`cli_command_count`: 34 top-level vs 43 recursive). Three instances now, in three subsystems — it is a property of keyword-proximity binding, not three coincidences.

    `.7`'s rule, which belongs in the writing guidance either way: **measure the audit's answer, do not predict it.**
    **Bead:** `beadloom-y3qu` (re-measured live on 2026-10-20 by BDL-083 S3b, `beadloom-wvcc`)
    **measured_on:** 2026-10-20 9.0.0

203. [2026-08-26] [LOW] Two stated behaviours in `doc_area` survive mutation — the rationale is documented and observed by nothing

    **Severity:** low (both are supporting decisions, not headline behaviour)
    **Context:** the `.6` reviewer ran the mutation testing `.5` did not: 8 mutations, 6 killed, 2 survived the full 7257-test suite.

    ```
    _area_depth tie-break flipped shallower -> deeper   7257 passed, 0 behavioural kills
    _normalise  hyphen/underscore folding removed       7257 passed, 0 behavioural kills
    ```

    Both docstrings state a rationale; no test observes it. Folding is not load-bearing on THIS repository because the rule learns a per-area vocabulary — which is exactly the TRUE HERE IS NOT TRUE shape: it will be load-bearing on the first adopter whose directories are spelled the other way.

    The reviewer's judgement, which is worth keeping: the missing mutation run would have added precisely these — *"the supporting decisions nobody thought to neuter because they are not the headline. Low yield, real, and cheap enough that it should become routine rather than a bead-by-bead choice."*
    **Bead:** `beadloom-oqo4` (re-measured live on 2026-10-20 by BDL-083 S3b, `beadloom-wvcc`)
    **measured_on:** 2026-10-20 9.0.0 (over the 1509 tests that name the rule; the full suite not run)

202. [2026-08-26] [MEDIUM] One `beadloom ci` run prints two different numbers for "CLI commands" under one name

    **Severity:** medium (#193's collision, live for a second fact and already shipped)
    **Context:** `.6` review, M5.

    ```
    doctor : "CLI has 34 commands registered"   (top-level only)
    audit  : cli_command_count: 43              (_count_click_commands recurses into groups)
    ```

    Both call it "CLI commands", in the same run, to the same reader. Neither is wrong; they count different things under one name — the same defect shape as #193's `framework_count`, which BDL-062 `.4` resolved by renaming. This one was not caught because nothing compares two subsystems' facts to each other.

    **PARTLY FIXED, re-measured 2026-09-29.** Fixed: `beadloom ci` no longer prints both numbers.
    Its doctor step shows a check count, and its docs-audit step lists `cli_command_count` as NOT
    VERIFIED. Remains: the two counts still disagree under one name. `doctor` prints `CLI has 44
    commands registered`, and `docs audit` computes 55 recursively.
    **Bead:** `beadloom-sgxz` (re-measured live on 2026-10-20 by BDL-083 S3b, `beadloom-wvcc`)
    **measured_on:** 2026-10-20 9.0.0

201. [2026-08-26] [MEDIUM] `--format porcelain` drops `message` — and porcelain is the default whenever stdout is not a terminal

    **Severity:** medium (the machine-readable path is the one that loses the distinction)
    **Context:** `.6` review, M2. Fourth instance of one class in one day. Measured on `warehouse-svc`, a project the reviewer built from scratch — not a fixture.

    `graph/linter.py:459-480` emits `rule_name:rule_type:severity:file_path:line:from_ref:to_ref` with no message field. So a `summary_facts` **total stand-down** and a **per-claim unverifiable** are byte-identical:

    ```
    summary-facts:rule_liveness:warn::::
    ```

    Everything distinguishing them lives in `message`, which porcelain does not carry — and `lint` selects porcelain **by default when stdout is not a TTY**, so every pipe, script and CI capture gets the collapsed form while an interactive run looks fine.

    Related and deliberately not merged: #198 (`sync-check` verified 0 of 363, Gate rc 0), #199 (the Gate's lint line reads identically for "checked nothing" and "one warning"), #197 (four rule types still hardcode `warn`). Four layers, one shape: **a reader cannot tell "checked nothing" from "nothing wrong".** BDL-062 fixed it at the rule layer and named it at the other three.

    Also here: `graph/linter.py:462`'s docstring states the format without `severity`, which the emitter does include (`m7`).
    **Bead:** `beadloom-ksub` (re-measured live on 2026-10-20 by BDL-083 S3c, `beadloom-al1i`)
    **measured_on:** 2026-10-20 9.0.0

200. [2026-08-26] [LOW] An inert `docs_audit.ignore` triple is neither computed nor reported — the check exists one layer up and was never built here

    **Severity:** low (nothing is currently inert; the defect is that nothing would notice if something were)
    **Context:** found by `beadloom-viaj.5` while testing the seams between this feature's beads.

    `.4` retired the `context-oracle` suppression **by hand** after the `framework_count` rename made it inert, and measured the inertness by hand (0 framework-family mentions over 58 documents). Nothing in the product would have told it. `config_sync._suppression_drifts` performs the equivalent check for a different suppression surface, so the pattern exists in the codebase — it was simply never applied to `docs_audit.ignore`.

    Current state, measured: 10 triples, 59 documents, 41 mentions, **all live**. So this is dormant, and the only reason it stayed dormant is that a person swept it manually this morning.

    This is `rule_liveness` applied to a suppression rather than a rule, and BDL-061 established the contract: *a rule, exclusion or glob that cannot match anything reports itself.* An `ignore` triple is an exclusion. It was left out of that sweep.
    **Bead:** `beadloom-jogg` (re-measured live on 2026-10-20 by BDL-083 S3b, `beadloom-wvcc`)
    **measured_on:** 2026-10-20 9.0.0

199. [2026-08-26] [LOW] The Gate's lint line cannot distinguish "the rule checked nothing" from "the rule found one warning"

    **Severity:** low (the information is not lost — the annotation lines below distinguish them, and `beadloom lint`'s own summary carries the qualifier; the one line a CI reader scans does not)
    **Context:** found by `beadloom-viaj.5`. Third instance of one class in one day, at a third layer.

    `application/gate.py:240-244` builds the step summary as `"N error(s), M warning(s)"` whenever any violation exists. A rule that stood down over its whole population emits one liveness finding at `warn`, so the line reads `0 error(s), 1 warning(s)` — byte-identical to a run where one ordinary warn-severity violation was found.

    The code comment explains the intent, and it is the fix for the *previous* instance of this class:

    ```
    # an inert rule always emits a finding, so `rules_inert > 0` already flips
    # this summary to the "0 error(s), N warning(s)" branch (BDL-061.48/.49)
    ```

    That change made inertness visible as *not clean*. It did not make it distinguishable from *warned*. `beadloom lint`'s rich summary carries the `rules_inert` qualifier; the Gate drops it on the way to the line a person actually reads in CI.

    **Not fixed, and not blocking 3.0.1** — deliberately, with the reasoning recorded so it can be overruled. Unlike `beadloom-viaj.9`, where `lint --strict` exited **0** while a blocking rule checked nothing, here the Gate does warn and the detail is one line below. That is an ambiguous summary, not a false verdict. Related: #198 (the same shape at `sync-check`), #197 (four rule types still hardcoding `warn`).
    **Bead:** `beadloom-i3d5` (re-measured live on 2026-10-20 by BDL-083 S3a, `beadloom-k6f1`)
    **measured_on:** 2026-10-20 9.0.0

197. [2026-08-26] [MEDIUM] Four other rule types still report a TOTAL stand-down as `warn`, so an escalation still evaporates for them

    **Severity:** medium (it is #195's second defect, unfixed for every rule type but the one that was measured)
    **Command:** `beadloom lint --strict`
    **Context:** the named residual of BDL-062 `.9`. #195 established that a rule which could check NONE of its population must not report that at `warn` when the project declared it blocking, and fixed it for `doc_area_coherence`.
    **Measured:** `liveness_finding` now takes a keyword-only `severity` defaulting to `warn`. Exactly one caller passes anything else. `summary_facts`, `scenario_coverage`, `module_coverage` and `unregistered_feature_candidate` all still emit their stand-down at the default, so a project that escalated any of them to `error` gets the same evaporation #195 describes.

    **Why it was not simply fixed in the same bead.** Only `doc_area_coherence` was measured. Each of the others has to be checked for what its "total stand-down" actually means — `scenario_coverage` stands legs down individually, and a rule that is partly inert is a different case from one that is wholly inert, which is the distinction the fix rests on. Escalating four rule types on one rule's evidence would be shipping four untested changes inside a fix, which is the shape this epic exists to remove.

    **Expected:** decide per rule type whether its stand-down is total or partial, and pass the declared severity where it is total. The seam already exists and needs no further design.

    **AMENDED 2026-08-27 by BDL-062 `.14`, and the amendment is the reason it was P0.**
    The filing treated the four as one population differing only in which had been measured.
    They are not one population, and the difference is the shipped default: `summary_facts`
    ships `error` while `module_coverage`, `scenario_coverage` and
    `unregistered_feature_candidate` all ship `warn` (read off the dataclass defaults). So
    for those three the evaporation reaches only a project that deliberately escalated the
    rule, whereas for `summary_facts` it reached **every** project that enabled it — and
    that rule is new in 3.0.1, so the defect was about to ship at blocking severity for the
    first time. "Medium, unfixed for every rule type but the one that was measured" was the
    wrong reading of the same facts.

    `summary_facts` measured and fixed in `.14`. The stand-down is TOTAL in `.9`'s sense on
    four independent measurements: `SummaryFactsRule` carries no legs (name, description,
    severity — nothing a partial inertness could be about), `is_live` is false exactly when
    the whole population yielded zero claims, the guard `continue`s past both emitters, and
    the real linter reported `rules_inert=1` with one finding at `warn` and
    `has_errors=False` on a `rules.yml` carrying no `severity:` key.

    **What the fix costs, stated because `.9`'s "costs an adopter nothing" does not
    transfer.** A graph `beadloom init -y --mode bootstrap` produced from a two-module
    project has 0 of 3 summaries stating a checkable fact, so a project enabling this rule
    on a small graph now goes red where it went green. The opt-out is `severity: warn` on
    the rule. The alternative was worse and is what 3.0.0 would have shipped: the rule read
    no number, said so at `warn`, and left `lint --strict` at the same exit code as a run
    where every number checked out.

    **Still open, narrower than the original filing.** Three rule types, all shipping
    `warn`, each needing its own total-vs-partial measurement — `scenario_coverage` stands
    legs down individually and is the one most likely to be *partial* rather than total.

    **A second question `.14` found and did not fix.** `summary_facts` counts a claim it
    could not verify as evidence of liveness: `is_live` is `bool(agreeing + disagreeing +
    unverifiable)`. A graph whose every claim is unverifiable therefore confirms and
    contradicts nothing while `rules_inert` reports 0, and each claim is reported at `warn`
    naming its node. That is not `.9`'s false green — the findings are printed and each
    names a node — so it is recorded rather than changed, and the per-claim `warn` is
    deliberate: an unverifiable claim is a gap in what the PROJECT computes, not a summary
    contradicting it.

    **Related:** #195 (the measured half), #172 (rule liveness), BDL-062.
    **Bead:** `beadloom-cdgn` (re-measured live on 2026-10-20 by BDL-083 S3c, `beadloom-al1i`)
    **measured_on:** 2026-10-20 9.0.0

190. [2026-08-23] [LOW] `docs audit` reads a version mentioned as an EXAMPLE as a claim about this project — a doc cannot cite anybody else's version

    **Severity:** low (it is a false positive with an obvious workaround, and it blocks a specific and now-recurring kind of sentence)
    **Command:** `beadloom docs audit` / the `docs-audit` step of `beadloom ci`
    **Measured** while documenting BDL-UX #183. The sentence *"a JavaScript project at `0.4.1` was told `2.2.0`"* — an illustration of the defect being fixed, in backticks — failed the Gate twice: `doc-fact-stale: version: doc says '0.4.1' but project state is '2.2.0'`. `doc_sync/scanner.py::_extract_versions` matches every `\bv?\d+\.\d+\.\d+\b` outside a version pin and hands each one to an exact-match comparison against the project's own version; there is no notion of a version that is *about something else*.
    **Why it is worth an entry:** the sentences this blocks are exactly the ones this epic keeps needing to write — "an adopter at X was told our Y". It is also the version-shaped cousin of #169, which drew the token boundary for counts and left versions to their own regex. The workaround used in `.58` was to rephrase (*"a JavaScript project a major version behind was told ours"*), which is weaker prose than the measurement deserved. Recorded rather than worked around silently, because the next writer will meet it and reach for `docs_audit.ignore`, which is the wrong door.
    **FOURTH INSTANCE, 2026-08-26 (BDL-062 `.4`), and this one is the sharpest.** The bead that made the root node's `(vX.Y.Z)` a checked claim then added a line to `CONTRIBUTING.md`'s release process explaining WHY the bump matters -- *"rather than letting it drift the way it drifted from 1.5.0 to 3.0.0 unnoticed"*. `beadloom ci` went rc 1 on `CONTRIBUTING.md:253: version "1.5.0" -> 3.0.0`. The sentence describing the drift the release checklist exists to prevent is a sentence the checker cannot survive, and the workaround was the same weakening this entry already recorded: *"letting it fall two majors behind unnoticed"*, which does not say what the two majors were. Three instances were prose about the epic; this one is prose about the RELEASE PROCESS, which every adopter reads.

    **FIFTH INSTANCE, 2026-09-08 (`beadloom-0mdo.65`).** The bead recorded the room its verdict was taken in — `CPython 3.13.7`, which this epic's own verdict discipline requires — and `docs audit` read it as a claim about the project's version and reddened the Gate. That is a third face again: not an example token and not a past tense, but which INTERPRETER a measurement was taken under.

    **PARTIALLY RESOLVED 2026-09-09 by `beadloom-0mdo.63`, and the split is at the level of the FIX rather than of the prose.** A version is now attributed to the nearest subject NAME to its left inside its own clause (see #253). That absorbs every face of this entry where a name STANDS BESIDE the number — the fifth instance's `CPython 3.13.7`, and this entry's own "a doc cannot cite anybody else's version" wherever the other product is named. It does not absorb two faces, and neither is a difference in wording:

    - **A version behind a preposition.** In *"a JavaScript project at `0.4.1` was told `2.2.0`"* the subject is present but not adjacent, and the second number is this project's while the first is not. Measured over this repository's whole markdown population — 700 version tokens across 400 files — the tokens preceding a version are `bd`, `CPython`, `git` and `Python` on one side and `in`, `to`, `the`, `is`, `at`, `from`, `Phase`, `Implemented`, `Release` and `dated` on the other. Walking past the prepositions to find a subject means deciding that `Release 2.1.0` and `Implemented 3.0.0` name products, which turns a stale claim into silence.
    - **A version that is MENTIONED rather than used.** `v2.2.0` in `docs/services/cli.md` is the example of a token the extractor must not read, printed inside the sentence stating the rule. No subject stands beside it because the sentence is about the token itself. Its triple stands.

    The fourth instance above — `CONTRIBUTING.md`'s *"drifted from 1.5.0 to 3.0.0"* — is neither: it is this project's OWN past version, with no foreign subject anywhere to find, which is #205's subject and not an attribution question at all.

    **Expected:** treat a version as a claim about THIS project only when the mention is attributive — near a project-version keyword, or in a line that does not already name another subject — the same clause-scoping `.45` gave the count facts. Failing that, an explicit inline escape (a fenced block, or a marker) so a doc can quote a foreign version without a tolerance entry.
    **Related:** #169 (the token boundary for counts), #161, #253 (the attribution rule that absorbed the foreign-subject face), #205 (the past tense), BDL-057 (the audit surface).

    **PARTLY FIXED, re-measured 2026-09-29.** The PARTIALLY RESOLVED line above still holds.
    Fixed: `Measured under CPython 3.13.7` is no longer flagged. Remains: `a JavaScript project at
    0.4.1` is still read as this project's version, and `drifted from 1.5.0 to 3.0.0` gives two
    stale mentions.
    **Bead:** `beadloom-6nk6` (re-measured live on 2026-10-20 by BDL-083 S3b, `beadloom-wvcc`)
    **measured_on:** 2026-10-20 9.0.0

184. [2026-08-23] [MEDIUM] `config-check --project <dir>` crashes with a raw sqlite error on a project that has no index — exit 1 with nothing on either stream

    **Severity:** medium (it is indistinguishable from a verdict, and it was silently corrupting a measurement while nobody noticed)
    **Command:** `beadloom config-check --project <dir>`
    **Context:** found by the `.57` agent while measuring a control case, and it is the manner of finding that matters: the agent was using a never-adopted project as a control to prove a fix did not over-report. The control's exit 1 was read as meaningful until it turned out to be a crash.
    **Issue:** on a project with no `.beadloom/beadloom.db`, the command dies with `sqlite3.OperationalError("unable to open database file")` and exits 1, printing nothing on stdout or stderr. A caller — a gate action, a script, an agent — sees a non-zero exit and no output, which is exactly the shape of a failing check.
    **Why it is worse than an ugly traceback:** an uninitialised project is a *legitimate, expected* state for this command, since `config-check` is one of the first things anyone runs. So the most likely first-contact experience with the command is a silent failure that reads as "your config is wrong" rather than "there is no index yet, run `beadloom init`".
    **Expected:** an absent index is an answer, not an exception — say so and exit on a code that means it (this is `unverifiable is not clean` again, from the caller's side rather than the checker's). At minimum, never exit non-zero with both streams empty: a verdict nobody can read is not a verdict.
    **Related:** #175 (a rebuilt index has nothing to compare against), #174, #146 — the same family, and this is the entry point.
    **Bead:** `beadloom-leio` (re-measured live on 2026-10-20 by BDL-083 S3d, `beadloom-d9te`)
    **measured_on:** 2026-10-20 9.0.0

179. [2026-08-23] [MEDIUM] How many rule types exist? Three documents give three answers and all of them are wrong

    **Severity:** medium (nothing is broken by it, but it silently scoped a P0 fix and would have left four rule types uncovered)
    **Command:** `beadloom lint`; `.beadloom/_graph/rules.yml` authoring
    **Context:** while implementing the rule-liveness fix (`beadloom-mr2l.48`), the agent found that the number of rule types is stated in four places and only one is right:

    | source | says |
    |---|---|
    | the bead brief (written by the coordinator) | 6 |
    | BDL-UX #172 | 6 |
    | `docs/domains/graph/features/rule-engine/SPEC.md` table | 7 |
    | `load_rules` dispatch | **9** (since BDL-051 S3a) |

    **Issue:** the agent counted against the loader rather than against any document, and covered all nine. Had it trusted its brief, four rule types would have kept counting clean while unable to match — the very false green the bead exists to close, shipped inside its own fix.
    **Why it is filed rather than left in a bead comment:** this is the third instance in two days of one fact with several sources and no owner — #171 (a bead's number in its own title vs. the id `bd` allocates), #177 (our `CLAUDE.md` vs. the vendored template), and now this. The recurring shape is that a *count* gets copied into prose, the code grows, and nothing compares them. It is also exactly what `docs-audit` exists for, which is the sharp part: the audit verifies counts against project state, and this count was never one of its facts.
    **Expected:**
    - Make the rule-type count a `docs-audit` fact, derived from the dispatch. The mechanism already exists; this number simply was not registered with it.
    - Correct the SPEC table and #172's text to nine.
    - More generally: a number that appears in both code and prose is a fact to be audited, not a sentence to be maintained. #173 already showed the audit is weaker than it looks (a green result covered 1 declared fact of 9), so registering more facts and fixing the audit are the same piece of work.
    **Related:** #171, #177 (one fact, several sources), #172, #173.

    **RE-MEASURED 2026-08-26 (BDL-062 `.4`). Two of the three asks are now done; the third grew a reason nobody had.**

    ```
    facts.rule_type_count.value        = 15   # SELECT COUNT(*) FROM rules
    COUNT(DISTINCT rule_type)          = 10   # the types this repo uses
    graph.rules.loader.AUTHORING_KEYS  = 12   # the types that exist
    ```

    Three numbers, and the fact's name claims the wrong one of them. That is unchanged since this entry was written; only the values moved.

    *Done.* The SPEC table now lists all twelve keys, and its claim to be "checked against the loader's own dispatch" is true for the first time — `test_rule_engine.py::TestTheSpecTableIsCheckedAgainstTheLoader` asserts the Keyword column equals `AUTHORING_KEYS` and that the stated cardinal is `len(AUTHORING_KEYS)`. Both were proved to bite by dropping a row and by mis-spelling the count. The loader's authoring keys are named once, as `AUTHORING_KEYS`, and its own "must have exactly one of" message is built from that set rather than from a second hand-written list.

    *Also done, and it was a second reader of the same stale knowledge:* `onboarding.scanner.rules_gen._detect_rule_type` mapped seven of the twelve keys, so `.beadloom/AGENTS.md` described three of this repository's fifteen rules to every agent that reads it as kind `(unknown)`. All twelve are mapped, and `test_every_authoring_key_the_loader_accepts_has_a_type` holds the map to `AUTHORING_KEYS`.

    **The new reason, and it is the sharp part.** The SPEC had said "the **ten** authoring keys" since the count was ten — spelled as a word. `_iter_number_tokens` reads digits, so a number written in letters is invisible to `docs audit`. The type count went stale twice (`doc_area_coherence`, then `summary_facts`) and no check could see it either time, while the instance count in the same sentence — written as a digit — was caught on the first run. So this fact is not merely misnamed: **a document can hold a stale number indefinitely by spelling it out**, and `unreadable_reason` does not name that limit. Matching number words would swamp the extractor with ambiguity, so the fix is probably not there; but the gate currently says nothing at all about it.

    **Still open, unchanged:** rename `rule_type_count` to `rule_count` with keywords meaning "rules this project declares", and give the type count its own fact if it is worth auditing. It remains a breaking change to `docs_audit.tolerances` / `docs_audit.ignore` keys in every adopter's config, which is why it is still a bead of its own. BDL-062 `.4` did exactly the same rename for `framework_count` -> `nodes_with_framework` (#193), so the shape of the work is now demonstrated rather than proposed.
    **MEASURED AGAINST THE FIXED AUDIT (`beadloom-mr2l.45`, 2026-08-24), and it changes the ask.** Registering the fact is necessary but NOT sufficient here, for two reasons the coverage report makes visible: (1) the document that states the number — `docs/domains/graph/features/rule-engine/SPEC.md` — matches `docs/**/features/*/SPEC.md` and is **never scanned**, so a registered fact would still read `not_covered` while the SPEC drifted; (2) the existing `rule_type_count` fact is a MISNOMER — it counts rows in the `rules` table (12 configured rules on this repo), not the loader's nine dispatch KINDS, and `FACT_KEYWORDS` maps `rule`, `rule type` and `rule kind` all to that one fact. Registering the dispatch count therefore means splitting the keywords and renaming the existing fact, which is a breaking change to `docs_audit.tolerances` / `docs_audit.ignore` keys in every adopter's config. That is a bead of its own, not a line in #173's fix.

    **PARTLY FIXED, re-measured 2026-09-29.** Fixed: the SPEC table and the AGENTS.md map are
    checked against `AUTHORING_KEYS`. Remains: `_collect_rule_type_count` in `doc_sync/audit.py`
    still counts rows of the `rules` table, so `rule type count` equals the rule count (19), and
    feature SPECs are still excluded from the scan. No open bead holds the rename.
    **Bead:** `beadloom-i7m2` (re-measured live on 2026-10-20 by BDL-083 S3b, `beadloom-wvcc`)
    **measured_on:** 2026-10-20 9.0.0

176. [2026-08-23] [LOW] An incremental `reindex` prints `Imports: 0` and `Rules: 0` on the run that refreshed them

    **Severity:** low (cosmetic, but it is a zero printed by the command whose honesty BDL-061 S2 restored)
    **Command:** `beadloom reindex`
    **Context:** found by the S2 review while watching the incremental path catch an injected boundary violation — the run genuinely re-extracted imports, and its summary said it had indexed none.
    **Issue:** `ReindexResult.imports_indexed` and `.rules_loaded` are only populated on the `--full` path (`application/reindex/full.py`), while the incremental path calls `reindex_file_imports()` without recording a count, so the CLI's `Imports:` / `Rules:` lines print the dataclass defaults. A reader cannot distinguish "no imports were touched" from "imports were refreshed and nobody counted them".
    **Expected:** either backfill both counters to the live DB totals on the incremental path — the fix #112 already applied to `Symbols:` for exactly this reason — or label them as per-run deltas and omit them when the path does not compute one. Same shape as #148: a number whose meaning depends on which path produced it.
    **Related:** #112 (closed, BDL-047 — the identical defect on `Symbols:`), #148.
    **Bead:** `beadloom-e5g0` (re-measured live on 2026-10-20 by BDL-083 S3d, `beadloom-d9te`)
    **measured_on:** 2026-10-20 9.0.0

167. [2026-08-22] [LOW] `sync-check` prints one `[stale]` line per pair, so a single stale doc reads as a wall of 28 identical lines

    **Severity:** low (pure signal-to-noise, but it lands on every agent at every gate)
    **Command:** `beadloom sync-check`
    **Context:** one doc with many watched symbols emits one line per pair. The output is 28 lines that differ in no visible way, and the count of distinct DOCUMENTS needing attention — the number the reader actually wants — has to be derived by eye.
    **Expected:** group by document: one line per doc with the pair count and the reasons, and the per-pair detail behind `--verbose` or `--json`.
    **MEASURED AGAIN AT GATE SCALE (BDL-061 S2b, 2026-08-24), and it is worse than filed.** The combined tree of a four-bead wave reported 28 stale pairs, all of them the SAME document (`docs/domains/onboarding/README.md`) — because `symbols_hash` is per `ref_id`, one changed file makes every sibling pair of that node stale. The Gate's output, `beadloom sync-check`'s output and `beadloom doctor`'s output each carried 28 near-identical lines, so the reader's first question — *is this one document or twenty-eight?* — could only be answered from `--json`. At gate scale the noise is not merely low signal-to-noise: it misrepresents the SIZE of the problem, which is what a reader decides how to spend an hour on.

    **PARTLY FIXED, re-measured 2026-09-29.** Fixed: freshness is per file since
    `beadloom-mr2l.78` (#182), and each line names its code file, so one change no longer prints
    28 identical lines. Remains: the report is one line per pair with no grouping per document,
    and a copy of main printed 533 lines.
    **Bead:** `beadloom-7qo4` (re-measured live on 2026-10-20 by BDL-083 S3b, `beadloom-wvcc`)
    **measured_on:** 2026-10-20 9.0.0

166. [2026-08-22] [MEDIUM] Adding one CLI command drifts six reference docs, and `sync-update --all --yes` does not cover them

    **Severity:** medium (the bulk escape hatch does not cover the surface that most often drifts in bulk)
    **Command:** `beadloom sync-update --all --yes`, `beadloom sync-check`
    **Context:** adding a single command (`beadloom guard`) put six `watches: cli` documents into `surface_drift`. `sync-update --all --yes` re-baselines hash/symbol pairs but not the reference-doc surface-drift path, so each of the six needed an individual `sync-update <ref>` — six commands to record one fact that was already known.
    **Expected:** `--all` should mean all, or say plainly which surfaces it does not cover. Ideally a surface change touching N reference docs is one attestation with N consequences, not N attestations.
    **Related:** #163 — bulk re-baselining is exactly the operation that needs to be recorded rather than made frictionless, so the fix here should count these, not just make them faster.
    **RE-MEASURED (BDL-061 S2b, 2026-08-24): the second half no longer holds, the first half does.** `sync-update --all --yes` DOES clear the reference-doc path — `_mark_synced_noninteractive` calls `mark_reference_synced(conn, None, project_root, all_docs=True)` and reports the count (measured on this repository at the close of S2b: `Re-baselined 7 reference doc(s)`, clearing all six drifted entries in one command) — so the six-commands-for-one-fact friction is gone. What remains is the shape: adding the single flag `sync-check --record-surface` drifted all six `watches:` documents at once, and the bulk form clears them with no record of which six were re-read. That is #163's objection, not a convenience one, and it is the half worth fixing: one attestation with N consequences should say what it attested to.

    **PARTLY FIXED, re-measured 2026-09-29.** Fixed: `sync-update --all --yes` clears reference
    docs, as the 2026-08-24 re-measure says. Remains: it prints only `Re-baselined N reference
    doc(s).` and never names the documents it re-attested (#163, #279).
    **Bead:** `beadloom-4wps` (re-measured live on 2026-10-20 by BDL-083 S3b, `beadloom-wvcc`)
    **measured_on:** 2026-10-20 9.0.0

163. [2026-08-20] [MEDIUM] `sync-update` can re-attest a doc nobody read — re-baselining silences `sync-check` without evidence

    **Severity:** medium (the freshness guarantee quietly weakens to "the hashes were reset", which is not what a green sync-check is read to mean)
    **Command:** `beadloom sync-update <ref>`, `beadloom sync-check`
    **Context:** `sync-check` compares hashes and `sync-update` resets them; nothing records whether the DOC was read or revised. During BDL-060 S4 this happened repeatedly — a dev change re-stales a domain doc, the baseline is reset to keep the gate moving, and the prose drifts silently. Concretely: the `vitepress-site` guide still described the landscape as "an interactive Mermaid diagram" and called Cytoscape "a follow-up" **after** the slice that shipped Cytoscape, while `sync-check` read 0 stale throughout.
    **Two distinct holes, needing different answers:**
    - **Prose with no pair.** A guide anchored to no symbol can never go stale. The only signal today is the opt-in, coarse `reference`/`watches` mechanism (BDL-057). Either make `watches` discoverable (warn when a `docs/guides/*.md` declares none) or let a doc watch a NODE rather than a symbol surface.
    - **Blind re-baseline.** Re-attesting without touching the doc is *sometimes* legitimate (an internal rename the doc never mentions), so it cannot be forbidden. Instead RECORD it: per pair, count re-baselines where the code symbols changed and the doc file did not. A high count means "attested but never revised" — a staleness SUSPICION the gate can surface as advisory. That is honest: it does not claim the prose is wrong, it says nobody has looked while the code moved underneath.
    **Related:** #161 catches a phantom symbol name; this catches prose that stopped being true while every number in it stayed correct.
    > Tracked as a bead (P2).
    **Bead:** `beadloom-9glj` (re-measured live on 2026-10-20 by BDL-083 S3b, `beadloom-wvcc`)
    **measured_on:** 2026-10-20 9.0.0 (the index schema read and doctor run)

162. [2026-08-20] [HIGH] 🔴 `doctor` should audit the PRODUCED graph, not just the code — island / unexplained-leaf / claim-without-evidence

    **Severity:** high (this is the generalization of four defects that shipped past a full role cycle and a green gate)
    **Command:** `beadloom doctor`, `beadloom ci`
    **Context:** #144, #157, #159 and the dropped `uses` edges all survived dev + test + review + tech-writer beads and a 6/6 gate. They share one shape: **every test verified a FUNCTION, and none verified the CLAIM the produced graph makes.** The graph asserted "this node depends on nothing" and nothing asked whether that was true. All four were found by a human clicking a node and asking exactly that; the audits that confirmed them were written by hand, ad hoc, at roughly ten lines each.
    **Proposed checks** (each measured on this repo during the S4 dogfood):
    1. **Code island** — a node with no first-party dependency in either direction whose files nothing references. `doctor`'s `isolated_nodes` cannot catch it, because `part_of` makes such a node look connected. Would have caught #160. Measured: exactly one true island, so the check must respect declared `uses` edges and non-code sources or it cries wolf.
    2. **Unexplained leaf** — a node reporting no outgoing dependency while its own files DO contain first-party imports. Every legitimate case is explainable (a true leaf imports nothing first-party; a container's only such imports are its `__init__` re-exporting its own parts). Anything else is an attribution bug. Measured: 30 of 64 nodes empty, all explained, zero unexplained.
    3. **Claim without evidence** — the inverse: a node claiming a dependency with no first-party import behind it.
    **Design notes:** these assert things about the ARTIFACT, so they belong in `doctor` (graph integrity), not `lint` (architecture rules). Ship as WARNING first — on an unfamiliar graph the island check will produce false positives until `uses` declarations catch up, and turning an existing project red on upgrade is the failure mode this log keeps recording against us. **The audits must not reuse the attribution helper they are auditing**, or a bug hides in both; the manual cross-check during the session used `grep` for exactly that reason.
    > Tracked as bead `beadloom-uxqc` (P1).
    **Bead:** `beadloom-uxqc` (re-measured live on 2026-10-20 by BDL-083 S3d, `beadloom-d9te`)
    **measured_on:** 2026-10-20 9.0.0

161. [2026-08-20] [MEDIUM] `docs audit` checks numeric facts but never checks that a documented identifier still exists

    **Severity:** medium (documentation can name a function the code no longer has, and every gate stays green — the failure mode this project exists to catch, in the gate's own blind spot)
    **Command:** `beadloom docs audit`, `beadloom ci`
    **Context:** While narrowing the `surface_registry` port from CLI+MCP to CLI-only, two functions were deleted from the code and left in two documents. Both files passed `beadloom ci` 6/6 on the release branch. `sync-check` did not object because it compares hashes and the pair had been re-baselined after the edit; `docs audit` did not object because it verifies numeric claims (version, node/edge counts, CLI-command and MCP-tool counts) and has no notion of a named symbol. They were found by a ten-line ad-hoc script written for an unrelated reason.
    **Issue:** the audit answers "is this number still true?" but not "does this name still exist?". The second question is cheaper to answer and catches a strictly worse class of error: a stale number misleads, a phantom symbol sends the reader — or an agent — after something that is not there.
    **Expected:** extend `docs audit` with an identifier check — for each backticked `name(` in a tracked doc, verify a matching `def`/`class` (or a documented external API) exists in the indexed symbols, reporting the doc, the name and the node. Care is needed for legitimate references to framework APIs (`pop_screen` from Textual) and to prose that mentions a removed symbol deliberately, so the check likely wants the same `docs_audit.ignore` escape hatch, with a named reason.
    **Measured:** an ad-hoc version of this check over the release branch's 13 changed docs produced exactly one hit, and it was a correct reference to a framework API — so the false-positive rate on a real tree looks workable.
    **Bead:** `beadloom-431c` (re-measured live on 2026-10-20 by BDL-083 S3b, `beadloom-wvcc`)
    **measured_on:** 2026-10-20 9.0.0

160. [2026-08-19] [HIGH] 🔴 AsyncAPI ingestion is documented as a capability but wired to nothing — `extract_payload_body` is reachable from no code path

    **Severity:** high (the docs promise an integration the product does not perform; a user pointing Beadloom at an AsyncAPI-described project gets nothing, silently)
    **Command:** `beadloom reindex` / `beadloom federate` on a project described with AsyncAPI
    **Context:** Found while dogfooding the BDL-060 S4 architecture map — the `asyncapi` node showed no dependency in EITHER direction. Verified independently of the graph: `grep` finds `src/beadloom/graph/asyncapi.py` referenced by **zero** other files under `src/`; only its two test files import it.
    **Issue:** the claim is explicit — `docs/domains/graph/features/federation/SPEC.md` says *"teams on AsyncAPI ingest the payload schema via the source-only `asyncapi.extract_payload_body` adapter"*, and the component DOC opens with *"Teams that already describe their AMQP messages with an AsyncAPI document…"*. What is true: the function works and is well tested (`test_asyncapi_ingest.py`, `test_asyncapi_fidelity.py`). What is false: that anything *ingests*. The loader never reads an AsyncAPI document, and nothing calls the adapter.
    **Why it survived:** this is the house failure mode one level up — not a check reporting success for work it did not do, but DOCUMENTATION claiming a capability the product does not deliver. It passed a dev bead, a test bead, a review bead, a tech-writer bead and a green gate, because every one of them verified the FUNCTION and none asked whether anything calls it.
    **Expected:** either wire it (the loader reads a configured AsyncAPI document per service and feeds `extract_payload_body` into the contract body, closing the claim) or correct the claim to "unwired building block" until that ships. The first is the real close — otherwise BDL-060 S3 delivers less than its SPEC states.
    **Related:** worth a machine check of its own — a **code island**: a node with no first-party dependency in either direction whose files nothing references. `doctor`'s `isolated_nodes` does not catch it, because `part_of` makes the node look connected. Measured here, `asyncapi` is the only true island (`ai_agents`/`ai-techwriter` are reached by subprocess, `vitepress-site` is not Python).
    > Tracked as bead `beadloom-g79p`. **DEFERRED by owner 2026-08-20** (P1→P2) — real but outranked; the adapter is inert, so nothing regresses while it waits. The implementation plan is recorded in `ROADMAP.md` under P1 → *"⏸ Deferred (planned, not scheduled) — wire the AsyncAPI ingestion path"* (`body_from:` declaration → loader resolution into the same body model → no silent no-op → determinism → end-to-end golden + an island guard → docs). What is NOT deferred is the honesty of the claim: if this slips much further, the federation SPEC sentence should be downgraded to "unwired building block".
    **Bead:** `beadloom-g79p` (re-measured live on 2026-10-20 by BDL-083 S3e, `beadloom-8pzg`; the owner's ruling is asked in PLAN.md, "S3 — rulings put to the owner")
    **measured_on:** 2026-10-20 9.0.0
    **Ruled 2026-10-20 by the owner** (BDL-083 S4 step 0, `beadloom-ba9w.28`): the five claims are downgraded to "an unwired building block" by `beadloom-ba9w.29` (BDL-083 S4); `beadloom-g79p`, the wiring, stays deferred and outside the epic.

158. [2026-08-19] [MEDIUM] No signal for a bounded context that is too large by SUBTREE — `max_symbols` now measures a node's own code only

    **Severity:** medium (a governance signal that used to exist is now unmeasured; recorded openly rather than papered over with a threshold)
    **Command:** `beadloom lint --strict`
    **Context:** Fixing #144 changed what `max_symbols` means: it counts the symbols a node OWNS (nested nodes excluded) instead of everything under its path prefix. That is what makes the rule's own remedy work — carving a subpackage out now genuinely relieves the parent. But the OLD metric also carried a second, legitimate signal: "this bounded context has grown too large overall". A domain decomposed into many features owns very little and will never trip the rule, however large its subtree becomes. Measured on Beadloom itself after the fix: `context-oracle`, `ai_agents` and `infrastructure` own **0** symbols each (every file belongs to a component/feature node) while their subtrees hold 99, 108 and 63.
    **Issue:** two different questions were riding on one number — "is this node's own code too big?" (own count, the re-scoping prompt) and "is this bounded context too big?" (subtree count, the split-the-domain prompt). Only the first is now expressible.
    **Expected:** a separate cardinality key for the second question rather than overloading `max_symbols` — e.g. `max_subtree_symbols` (all symbols under the node's source, the old semantics) and/or `max_children` (how many nodes are `part_of` it). Keeping them distinct is the point: a threshold that silently answers whichever question happens to be convenient is how a metric stops meaning anything.
    > Deliberately NOT folded into the `domain-size-limit` threshold when it was recalibrated 290 → 180.
    **Bead:** `beadloom-1d70` (re-measured live on 2026-10-20 by BDL-083 S3c, `beadloom-al1i`)
    **measured_on:** 2026-10-20 9.0.0

149. [2026-08-05] [LOW] `graph --format c4 --level component --scope <ref>` on a node with no internals prints a single useless `C4Container` instead of saying so

    **Severity:** low (silently useless output rather than an error — reads as a rendered diagram)
    **Command:** `beadloom graph --format c4 --level component --scope <ref_id>`
    **Context:** Dogfood: an integration offers a "detailed diagram of one container" view and passes whatever node the user names.
    **Issue:** when `<ref>` is a leaf (no nested nodes), the command exits 0 and emits a valid-but-empty C4 diagram — one `C4Container` block, no internals. Rendered, it is a single box. There is no signal distinguishing "this node has no internals" from "here are its internals", so a caller cannot tell the user the truth without pre-checking the graph itself.
    **Expected:** exit non-zero (or print an explicit note) when `--scope` resolves to a node with no contained nodes, so the caller can fall back to a neighbourhood view and say why.
    **Workaround:** downstream detects the degenerate output and falls back to the node's neighbourhood diagram plus an honest note to the reader.
    **Bead:** `beadloom-qxp2` (re-measured live on 2026-10-20 by BDL-083 S3e, `beadloom-8pzg`)
    **measured_on:** 2026-10-20 9.0.0

148. [2026-08-05] [MEDIUM] `lint` prints machine porcelain when stdout is not a TTY — the human summary line vanishes in a pipe, so the documented output is not what a program receives

    **Escalated 2026-08-22 — this is not cosmetic, it produces wrong conclusions.** `sync-check` has the same TTY-dependent shape, and it corrupted the coordinator's own verification twice in one session while investigating a suspected gate defect. Counting `beadloom sync-check | grep -c '^stale'` returned **0** on a tree with genuinely stale pairs, because the piped shape omits the per-pair lines the interactive shape prints. Measured on the same tree, same moment: piped grep count **0**, exit code **2**, `--json` **2 stale pairs**. The first reading was used to conclude — wrongly — that `reindex` re-baselines sync pairs and that the gate could be turned green by running it twice. Neither is true. A monitoring surface whose shape depends on whether a human is watching will be sampled by programs and by agents, and it will silently give them the wrong number. **Any agent instruction to "count the stale lines" is unsound today**; the exit code and `--json` are the only trustworthy contracts, and that should be stated in the docs until the shape is stable.

    **Severity:** medium (contract differs by TTY; parsers written against the documented/human output silently see nothing to parse)
    **Command:** `beadloom lint` / `beadloom lint --strict`
    **Context:** Dogfood: an integration captures `lint` output to summarise it for a chat reader.
    **Issue:** interactively `lint` ends with `N violations, M rules evaluated`; through a pipe that summary line is absent and the output switches to a porcelain form. Nothing in `--help` mentions a TTY-dependent format, and there is no `--porcelain`/`--json` flag to select the shape deliberately, so a caller cannot ask for a stable contract — it just gets a different one depending on how it was invoked.
    **Expected:** keep one shape by default and gate the machine form behind an explicit flag (`--porcelain`/`--json`), or emit the summary line in both modes. TTY-dependent output shape should never be the only way to get the documented text.
    **Workaround:** downstream reconstructs the verdict from the porcelain lines and appends its own summary.

    **PARTLY FIXED, re-measured 2026-09-29.** Fixed: `lint --format rich|json|porcelain|github`
    selects the shape, and `sync-check` has `--porcelain` and `--json`. The flag dates from
    BDL-007, so "no flag to select the shape" was already false. Remains: the default still
    switches on the TTY, and piped `lint` prints porcelain rows with no `Errors/Warnings` summary
    line.
    **Bead:** `beadloom-i8k1` (re-measured live on 2026-10-20 by BDL-083 S3c, `beadloom-al1i`)
    **measured_on:** 2026-10-20 9.0.0

147. [2026-08-05] [HIGH] 🔴 `beadloom lint` MUTATES the index — a read-only-sounding verb writes to `beadloom.db`, and there is no read-only mode without `--no-reindex`

    **Severity:** high (a verification verb has a side effect on the artifact it verifies; blocks any least-privilege/read-only integration)
    **Command:** `beadloom lint` (vs `beadloom lint --no-reindex`)
    **Context:** Dogfood on a downstream project wiring a STRICTLY read-only introspection seam (an agent may run a fixed allowlist of read subcommands and must not mutate repository state). `lint` was assumed read-only — it *reports* violations.
    **Issue:** plain `lint` performs an implicit reindex and rewrites `.beadloom/beadloom.db`. Measured by sha256 of the DB file: before `2cfb…`, after `beadloom lint` `15cd…` (changed), after `beadloom lint --no-reindex --strict` unchanged. So the only read-only form is `--no-reindex`, and nothing in `lint --help` marks the default as state-mutating. A read-only integration that trusted the verb would silently mutate the index — and, worse, would mutate it under a concurrently-running gate.
    **Compounding:** `--strict` is also required for a non-zero exit on an `error`-severity violation; plain `lint` exits 0 while printing the violation. A caller checking only the exit code reads a real boundary break as clean (same false-green family as #142/#146).
    **Expected:** make `lint` read-only by default (reindex only on an explicit `--reindex`), or at minimum document the write in `--help` and warn when the index is written by a verb the user invoked to *check* something. Ideally `--no-reindex` becomes the default and the docs name the trade-off (possibly stale graph) explicitly.
    **Workaround:** downstream pinned the argv form to `lint --no-reindex --strict` and added a test asserting the DB hash is unchanged across the call.
    > **Fixed in BDL-061 S2 (`beadloom-mr2l.5`), verified in `.6` and again in `.7`.** `lint --no-reindex` is a genuine read-only path — `beadloom.db` is byte-identical afterwards under both `journal_mode=wal` and `journal_mode=delete`, and a MISSING index is now exit 2 with `index not found … Run 'beadloom reindex' first` instead of an empty database created in the same breath and reported clean. `--help` states that the default writes, and plain `lint` names on stderr that its exit code stays 0 over error-severity violations without `--strict` (the code itself is deliberately unchanged: turning it would flip an adopter's green pipeline red).
    > **Two residues, both measured, both unfixed.** (a) On a WAL index the read-only form still creates and leaves `beadloom.db-wal` / `beadloom.db-shm`, so byte-identity is a property of the FILE, not of `.beadloom/`. (b) **`--no-reindex` answers about the INDEX and never says so:** with a real error-severity crossing on disk and a stale index, `lint --no-reindex --strict` printed `0 violations, 12 rules evaluated` at rc 0, silent on both streams, while plain `lint --strict` on the same tree exited 1 — and `beadloom ci --no-reindex` reported `lint PASS` over that same live violation. The flag is exposed to adopters (`.github/actions/beadloom-gate` has a `no-reindex` input; `docs/guides/ci-setup.md` recommends `beadloom ci --no-reindex` in the GitLab example), so #147's fix created a second way to lint a stale graph. `file_index` already stores a sha256 per path, so "N files differ from the index" is one query. **Documented in `docs/services/cli.md` and `docs/guides/ci-setup.md`; no bead yet.**

    **PARTLY FIXED, re-measured 2026-09-29.** Fixed: `lint --no-reindex` leaves `beadloom.db`
    byte-identical (same sha1, measured by the audit on a copy of main). Remains: (a) on a WAL
    index it leaves new `-wal` and `-shm` files, and (b) it says nothing when the index is older
    than the tree. Neither residue has a bead.
    **Bead:** `beadloom-tlzl` (re-measured live on 2026-10-20 by BDL-083 S3c, `beadloom-al1i`)
    **measured_on:** 2026-10-20 9.0.0

145. [2026-08-03] [MEDIUM] `ctx <ref> --json` returns the REPO-WIDE `code_symbols` array, not the focused node's — an agent sizing/inspecting a node from its own context bundle reads every other package's symbols

    **Severity:** medium (agent-facing correctness; silently wrong data, not an error)
    **Command:** `beadloom ctx <ref-id> --json`
    **Context:** Dogfood on a downstream DDD project. An orchestrator wanted to verify a `max_symbols` rule independently ("how big is this node really?") and did the obvious thing: `beadloom ctx <node> --json` → count `code_symbols`. The node held **172** symbols; the bundle returned **1342** — every symbol in the repository, spanning all 12 top-level packages, while `focus.ref_id` correctly named the single node.
    **Issue:** The JSON bundle's `code_symbols` is not scoped to the focused subgraph. `focus`/`graph` are node-scoped, so the payload *looks* node-scoped — the mismatch is invisible without cross-checking against the DB. Any consumer that treats the bundle as "this node's context" (an agent budgeting tokens, counting symbols, or reasoning about what the node contains) is silently wrong, and wrong in the direction of "everything looks huge and entangled". Related to #95, which describes the same query as a **performance** problem and states the result is "then filter[ed] to the subgraph in Python" — in the `--json` output that filtering is not observable, so either it does not happen on this path or it is applied to other fields only.
    **Expected:** `code_symbols` scoped to the focused node's `source` (plus explicitly-included neighbours), or — if repo-wide is deliberate for context-priming — a distinct field name (`repo_symbols`) and a `focus_symbols` counterpart, so consumers cannot mistake one for the other.
    **Workaround:** Query the index directly: `SELECT COUNT(*) FROM code_symbols WHERE file_path LIKE '<source>%'`.
    **Bead:** `beadloom-pprp` (re-measured live on 2026-10-20 by BDL-083 S3d, `beadloom-d9te`)
    **measured_on:** 2026-10-20 9.0.0

140. [2026-07-29] [LOW] `ci`/`sync-check` doc-stale output is one line PER stale symbol occurrence — a wide signature change floods the summary with hundreds of near-duplicate `::error` lines

    **Severity:** low (correctness fine; scannability poor)
    **Command:** `beadloom ci` / `beadloom sync-check`
    **Context:** A single refactor that threads a new parameter through many collaborators (one signature change rippling into ~a dozen call-sites + one new package) produced **216 stale symbol/hash pairs**. `beadloom ci` emitted a `::error ... doc-stale ...` line for **each** occurrence — dozens of visually-identical lines for the same doc — so the human/agent scanning the CI failure can't quickly see WHICH docs need a `sync-update`, only that "many" do.
    **Issue:** Stale output is per-(symbol,occurrence), not grouped per-doc/per-ref. There is no rolled-up summary ("N stale across M refs: <ref-list>"). Also fires on **test-only** commits (a test signature touch), which is noisy for a test wave that legitimately defers docs to a later tech-writer step.
    **Expected:** Group the stale report by ref/doc with a count (`conversation: 41 stale`, `application: 118 stale`, …) + a one-line total, so the fix target (`sync-update <ref>`) is obvious at a glance. Optionally a `--summary` mode. Per-occurrence detail behind `--verbose`.
    **Workaround:** `beadloom sync-check --json` and group client-side; defer to the tech-writer `sync-update` wave regardless of the noise.

    **PARTLY FIXED, re-measured 2026-09-29.** Fixed: findings are one per doc-code pair
    (`doc-stale` per pair in `application/gate.py`), not one per symbol occurrence. Remains: there
    is no grouping per ref or document and no summary line, and `sync-check` on the tree printed
    533 per-pair lines with no total.
    **Bead:** `beadloom-7qo4` (re-measured live on 2026-10-20 by BDL-083 S3b, `beadloom-wvcc`)
    **measured_on:** 2026-10-20 9.0.0

138. [2026-07-02] [MEDIUM] `docs generate` silently no-ops on a coarse graph; no monolith-drift guard; `component`→`DOC.md` not generated

    **Severity:** medium (product docs rot silently; no signal to the agent)
    **Command:** `beadloom docs generate` / `beadloom reindex` / `beadloom doctor`
    **Context:** Dogfood on the downstream project. Its graph = 4 nodes (1 service + 3 domain), all source tagged blanket `beadloom:domain=bob` (186 files, 0 feature/component). `docs/architecture.md` had grown to **4095 lines / ~110 hand-appended feature sections**, while Beadloom's own tree (65 nodes → 32 SPEC + 19 DOC) is the target. The tech-writer kept appending to the monolith because the graph never grew a node to anchor a per-feature SPEC.
    **Issue:**
    1. `generate_skeletons()` (`onboarding/doc_generator.py`) is purely node-driven (`kind in {domain,service,feature}`). On a coarse graph it emits nothing and exits 0 — **no warning** that doc granularity is far below code granularity. The failure mode is invisible: a project can accumulate a 4k-line `architecture.md` and the tool never flags it.
    2. **No monolith-drift detector:** no `sync-check`/`doctor`/`lint` signal that `architecture.md` line-count ≫ per-node docs, or that a domain has N source subpackages/skills but 0 feature/component nodes, or that all `beadloom:` tags are one coarse domain.
    3. `component` nodes are **excluded** from generation, yet the recommended tree uses `components/<c>/DOC.md`. Every component DOC must be hand-authored — no skeleton, unlike feature `SPEC.md` (parity gap).
    **Expected:**
    - `docs generate`/`doctor` warns when a domain's source subpackages/skill files outnumber its feature/component nodes (a granularity-coverage metric), and when `architecture.md` size vastly exceeds generated per-node docs.
    - Optionally: during reindex, SUGGEST feature/component nodes from directory structure (`src/<domain>/<subpkg>/`, per-skill files) even without explicit `beadloom:feature=` tags.
    - Generate a `DOC.md` skeleton for `kind: component` (parity with feature SPEC).
    **Workaround (the downstream project-side):** re-annotate source with granular `beadloom:feature=`/`component=` tags + rebuild `services.yml` with feature/component nodes, then `docs generate` + migrate `architecture.md` sections (tracked as the downstream project-Issues #1–#4).
    **Bead:** `beadloom-uh5u` (re-measured live on 2026-10-20 by BDL-083 S3b, `beadloom-wvcc`)
    **measured_on:** 2026-10-20 9.0.0

134. [2026-06-16] [LOW] `sync-update --yes --all` never reaches fixpoint for `reference` (`watches=`) docs — surface_drift re-flagged every run

    **Severity:** low (warn-only — does NOT block the Gate or `sync-check` exit code)
    **Command:** `beadloom sync-update --yes --all` (repeated)
    **Context:** BDL-059 S4 integration. After decomposing graph/cli into packages, the 7 `reference` docs (`watches=cli,graph,flow.yml` — README/CHANGELOG/architecture/cli.md/sync-check SPEC) showed `surface_drift`. Each `sync-update --yes --all` printed `Re-baselined 7 reference doc(s)`, but the very next call re-baselined the SAME 7 — never converging to 0, unlike the symbol-pair `sync_state` which fixpoints in one pass.
    **Issue:** The `reference_state` surface signature does not "stick" after `sync-update` (re-computed signature differs from the just-stored one, or `--all` doesn't persist the reference-doc re-attestation the way it persists symbol pairs). Because `surface_drift` is warn-only, `beadloom ci` and `sync-check` still exit 0 — so it is cosmetic, but it breaks the fixpoint invariant the F4.1 loop relies on and is noisy on every integration.
    **Expected:** `sync-update --all` should re-attest `reference` docs so a subsequent `sync-check`/`sync-update` reports them fresh (0 re-baselined on the second pass), matching symbol-pair behavior.
    **Workaround:** None needed for the Gate (warn-only, exit 0). Ignore the repeated count; confirm `beadloom ci` rc0 + the `TestSyncCheckNewPairs` test green as the real signal.

    **PARTLY FIXED, re-measured 2026-09-29.** Fixed: the drift converges. In a git-initialised
    copy, 7 surface-drift lines went to 0 after one `sync-update --yes --all`. Remains: every pass
    still prints `Re-baselined 10 reference doc(s).`, so the command's own count never reaches 0.
    **Bead:** `beadloom-4wps` (re-measured live on 2026-10-20 by BDL-083 S3b, `beadloom-wvcc`)
    **measured_on:** 2026-10-20 9.0.0

95. [2026-05-28] [MEDIUM] Per-bundle full table scan of `code_symbols` won't scale; L2 `bundle_cache` is not on the build path

    **Severity:** medium
    **Command:** `beadloom prime` / `beadloom ctx <id>`
    **Context:** Self-audit (2026-05-28). Invisible on this repo (506 symbols); a latent scale problem for the large monorepos a "context oracle" targets.
    **Issue:** `build_context` (`context_oracle/builder.py:377`) calls `_collect_code_symbols` (`:256`), which runs `SELECT * FROM code_symbols` (`:267`) and `json.loads(row["annotations"])` per row (`:268`) on EVERY bundle build, then filters to the subgraph in Python — O(total symbols in repo) per `prime`/`ctx` call. A SQLite L2 cache exists (`context_oracle/cache.py` → `bundle_cache` table) but `build_context` does not consult it on the hot path.
    **Expected:** Filter symbols in SQL by the subgraph's ref_ids (indexed join), avoid per-row JSON parsing of non-matching rows (e.g. a `symbol_annotations(ref_id, symbol_id)` table or an indexed `ref_id` column), and/or wire `build_context` through the existing `bundle_cache`.
    **Workaround:** None needed at small scale.

    **PARTLY FIXED, re-measured 2026-09-29.** Fixed: the L2 cache is on the build path, because
    `ctx` and the MCP server go through `build_context_cached` with `SqliteCache`. Remains: on a
    cache miss, `_collect_code_symbols` still runs `SELECT * FROM code_symbols` and parses every
    row's JSON (`context_oracle/builder.py`).
    **Bead:** `beadloom-ay6b` (re-measured live on 2026-10-20 by BDL-083 S3d, `beadloom-d9te`)
    **measured_on:** 2026-10-20 9.0.0 (read in the code, not timed)

---

## Improvements

> Proposals, not defects. The twelve proposals from the first field tests of March 2026 moved
> to the archive on 2026-10-05, unmeasured since they were written.

### Index

| No | Date | Severity | What | Bead |
|---|---|---|---|---|
| 156 | 2026-08-19 | medium | Context rot explains WHY a long instruction file stops being followed | `beadloom-ba9w.8` |
| 96 | 2026-05-28 | medium | Test suite is volume-heavy but brittle: implementation-coupled and rarely parametrized | `beadloom-slxk` |

### Entries

156. [2026-08-19] [MEDIUM] Context rot explains WHY a long instruction file stops being followed — plus selective escalation as a second graph-derived feature

    **Reference added 2026-10-11:** *Evaluating AGENTS.md* (arXiv 2602.11988) measures that auto-generated repository-level context files can lower task success and raise cost — the agent follows the extra instructions without finding the code faster. A warning against "more instructions → better agent", the premise slice H (`beadloom-ba9w.8`) is written against; not a result about Beadloom's own mechanism.

    **Severity:** medium (sharpens the root cause in #153 and adds one concrete feature; the rest is confirmation)
    **Command:** design-level — `prime`, the emitted `CLAUDE.md`/role files, wave escalation
    **Context:** two further public Anthropic publications: *Effective context engineering for AI agents* (engineering) and the *2026 Agentic Coding Trends Report*.

    ### A. 🔴 The mechanical root of #153 is measurable, not motivational

    #153 explained skipped rules by delivery mechanism and instruction count. The context-engineering piece gives the sharper reason: **context rot** — *"as the number of tokens in the context window increases, the model's ability to accurately recall information from that context decreases."*

    So a ~640-line instruction file is not merely competing for attention; **recall of its contents degrades measurably as context fills** — which is exactly when a long session needs the rules most. That reframes the fix: shortening the scaffolded `CLAUDE.md` is not tidiness, it is the difference between rules that are recalled and rules that are present but unread.

    The same piece names the design target — *"the smallest possible set of high-signal tokens that maximize the likelihood of some desired outcome"* — which is precisely what `prime` already aims at, and gives the failure it must avoid: the **"right altitude"** between *"hardcoding complex, brittle logic"* and *"vague, high-level guidance that fails to give the LLM concrete signals"*. A scaffolded flow file that mixes narrative lessons with imperative process sits at both wrong altitudes at once.

    **Implication for the emitted scaffold:** split by function, not by topic — a short imperative core that must survive to the end of a long session, and referenced companion documents for narrative rationale. Also: anything that must outlive compaction belongs in a file or the tracker, never in context (the scaffold's `PreCompact` hook re-primes, but *"overly aggressive compaction can result in loss"*).

    ### B. Role agents should return a bounded, distilled result — state it as a contract

    Sub-agent architectures are described as specialized agents returning a *"condensed, distilled summary"* of typically **1,000-2,000 tokens** to a coordinating agent. A scaffolded role file can carry that as an explicit output contract rather than leaving the shape to the agent — which also protects the coordinator's own context from the rot in (A). Complements #155 C: the reviewer's *input* is diff+spec, its *output* is a bounded verdict.

    ### C. 🔴 Selective escalation is the second thing only the graph can decide

    The trends report's oversight direction: *"Agents learn when to ask for help, rather than blindly attempting every task"*, and *"human oversight shifts from reviewing everything to reviewing what matters"*. It also names, as a needed capability, *"development environments that show the status of multiple concurrent agent sessions and version control workflows that handle simultaneous agent-generated contributions"* — the space a graph-aware TUI plus merge serialization already occupies.

    "What matters" is a graph question. Beadloom can compute escalation-worthiness from properties it alone holds: how many nodes depend on the one being changed (blast radius via `why`), whether the change crosses a declared boundary, whether it touches a node carrying invariants, whether the doc for that node is stale. That turns "escalate when unsure" — which no prompt reliably produces — into a rule the harness evaluates. Pairs with #155 A: the graph decides **what may run in parallel**, and here **what must stop for a human**.

    ### D. Sober framing worth keeping in the product's positioning

    From the same report's own research: developers use AI in roughly **60%** of their work but report being able to *"fully delegate"* only **0-20%** of tasks; the summary calls the goal *"not to remove humans from the loop"* but to make human attention count. A flow product should therefore be honest that it is building **supervised delegation**, and that gates exist because delegation is partial — not as a temporary scaffold to be removed when models improve. This matches #155's closing quote that coordination does not emerge from greater individual capability.

    **Expected:** #153's "shrink the scaffolded instruction file" item is re-justified by context rot rather than taste; role files gain an output-size contract; and escalation joins wave-shaping as a graph-derived decision.
    **Notes:** confirmatory (no action needed): structured note-taking outside the context window validates the tracker+specs model; *"bloated tool sets that cover too much functionality or lead to ambiguous decision points"* is a named failure worth auditing the MCP/introspection surface against.
    **Bead:** `beadloom-ba9w.8` (re-measured live on 2026-10-20 by BDL-083 S3f, `beadloom-3jlv`)
    **measured_on:** 2026-10-20 9.0.0 (design-level: where the work is held, read in the tracker)

96. [2026-05-28] [MEDIUM] Test suite is volume-heavy but brittle: implementation-coupled and rarely parametrized

    **Severity:** medium
    **Context:** Self-audit (2026-05-28). Test:source ratio ≈1.9:1 (~48K test LOC / ~25K src LOC), 2576 test functions.
    **Issue:** The volume reflects breadth, not depth: only ~4 uses of `@pytest.mark.parametrize` (test bodies are copy-pasted instead of data-driven), and ~193 accesses to private attributes (`._foo`) in tests — assertions welded to current internals that will break on refactor. `test_tui.py` alone is ~5989 LOC for a low-value surface. This brittleness will make the #91 architecture refactor far more painful than necessary.
    **Expected:** Before the #91 refactor: (a) convert copy-pasted test groups to `parametrize`; (b) replace private-attribute assertions with behavior / public-API assertions; (c) reassess whether the TUI warrants ~6K LOC of tests. Treat coverage as a means, not the `fail_under=80` number as the goal.
    **Bead:** `beadloom-slxk` (re-measured live on 2026-10-20 by BDL-083 S3f, `beadloom-3jlv`)
    **measured_on:** 2026-10-20 9.0.0

---

## Closed numbers that must stay written

> One line per number that a check still resolves here: numbers claimed in the ledger
> (262 and higher), and numbers the shared media of `beadloom waves` cite as evidence. The
> text of each is in `archive/BDL-UX-Issues-closed.md`.

354. ~~[2026-10-19] [MEDIUM] a merge-slot `release` made after `git push` lands in no merged commit, so `master` carries the slot held by a closed bead and the next clone's `acquire` is refused~~ **CLOSED** (BDL-083 S3, verified 2026-10-20)
353. ~~[2026-10-19] [HIGH] on a Windows checkout the index stores paths with `\` while `source:` is written with `/`, and every `source:` match is a raw string compare~~ **CLOSED** (the Darwin half, ruled by the owner 2026-10-20; the Windows half not measured)
352. ~~[2026-10-19] [MEDIUM] the TUI lint panel counts warnings by the severity `warning` while the engine emits `warn`, so every warn finding shows as info and the panel's warning count reads 0~~ **CLOSED** (duplicate of #292, BDL-083 S3, 2026-10-20)
335. ~~[2026-10-18] [MEDIUM] `clean-room --carry` refuses the whole room for a path the tree no longer holds, carries no deletions or renames, and copies a shared file whole with a neighbour bead's edits in it~~ **CLOSED** (BDL-083 S3, verified 2026-10-20)
334. ~~[2026-10-18] [HIGH] `config-check` is red in a clean room and in a `git worktree` (`.claude/CLAUDE.md stale`, `config-drift`) and green in the main checkout of the same files, and the verdict does not say what it compared~~ **CLOSED** (BDL-083 S3, verified 2026-10-20)
333. ~~[2026-10-18] [MEDIUM] `clean-room` builds no environment for a Python project under `backend/` and its "Measure in the room" hint prints Beadloom's own layout (`PYTHONPATH=<room>/src ... -m pytest <room>/tests`, `import beadloom`)~~ **CLOSED** (BDL-083 S3, verified 2026-10-20)
332. ~~[2026-10-18] [HIGH] `rooms` reads the root `pyproject.toml` and `.github/workflows` only: a monorepo with `backend/pyproject.toml` and `.gitlab-ci.yml` declares 0 rooms, and `ci` prints `0 of 0 declared room(s)` naming no leg~~ **CLOSED** (BDL-083 S3, verified 2026-10-20)
331. ~~[2026-10-18] [MEDIUM] `issue-number check` exits 0 on a declared but missing log (`no leg ran`) while the Gate's `issue-log` step on the same tree is red~~ **CLOSED** (BDL-083 S3, verified 2026-10-20)
330. ~~[2026-10-18] [HIGH] `scope-check` judges against trunk, so a branch cut from an unmerged feature branch gets the parent's whole diff: 304 `outside-the-declared-axes` warnings about files the work item never touched~~ **CLOSED** (BDL-083 S3, verified 2026-10-20)
329. ~~[2026-10-18] [HIGH] `ci` "owned by" attributes a neighbour bead's findings: 36 findings owned by a bead that touched none of the files, twice in one week~~ **CLOSED** (BDL-083 S3, verified 2026-10-20)
328. ~~[2026-10-18] [HIGH] `rule_liveness` calls a live `forbid_import` rule dead: `to: os/**` "matches 0 of 274 import paths, cannot fire" while `import os` fires it — and two reviews concluded the boundary was unchecked~~ **CLOSED** (BDL-083 S3, verified 2026-10-20)
327. ~~[2026-10-18] [MEDIUM] the pre-commit ruff leg hides stderr and prints "ruff lint violations" when ruff is not installed, and runs from the root ignoring a `pyproject.toml` in a subfolder~~ **CLOSED** (BDL-083 S3, verified 2026-10-20)
326. ~~[2026-10-18] [HIGH] the pre-push Gate hook exits 0 silently when `beadloom` is not on PATH, and pre-commit never runs `beadloom lint`: an FSD layer violation (widgets → app) reached the remote with both hooks installed~~ **CLOSED** (BDL-083 S3, verified 2026-10-20)
322. ~~[2026-10-11] [LOW] the README pair says 15 authoring keys (the loader has 17), `ctx` is said to return the rules in force, `why` what breaks, and `architecture.md` claims `<20ms` three times unmeasured~~ **CLOSED** (BDL-083 S3, verified 2026-10-20)
318. ~~[2026-10-11] [MEDIUM] the Gate has no per-step exception boundary and no 'checker error' status, so 'never short-circuit' holds for FAIL results and not for exceptions~~ **CLOSED** (BDL-083 S3, verified 2026-10-20)
315. ~~[2026-10-10] [MEDIUM] `sync-update <ref> --yes --pair <doc> --code <file>` clears pairs it was not asked to attest~~ **CLOSED** (BDL-083 S3, verified 2026-10-20)
313. ~~[2026-10-10] [MEDIUM] `init --project .` names the root service `''` (`Path('.').name`), so on a JVM or Swift project `init` exits 1 with `domain-needs-parent`~~ **CLOSED** (BDL-080, PR #98)
311. ~~[2026-10-10] [MEDIUM] `clean-room` installs with `uv pip install -e`, ignoring `uv.lock`, so a room resolves dependencies CI never sees~~ **CLOSED** (BDL-083 S3, verified 2026-10-20)
307. ~~[2026-10-07] [MEDIUM] the portal's Source link is a permalink to the built commit, so a local build from an unpushed commit links to a 404 on every node~~ **CLOSED** (BDL-080, PR #98)
306. ~~[2026-10-07] [MEDIUM] a box's card says `Debt 0` from the box's own score while its activity rolls up from its parts — two populations on one card, unnamed~~ **CLOSED** (BDL-080, PR #98)
305. ~~[2026-10-07] [MEDIUM] `Rule findings: none` on a node card is indistinguishable from "lint never ran", and the 36 findings bound to no node are shown nowhere on the portal~~ **CLOSED** (BDL-080, PR #98)
304. ~~[2026-09-29] [HIGH] a replacement for a heuristic was proven "no worse than main" one ecosystem at a time, so the review found the same regression three times~~ **CLOSED**
303. ~~[2026-09-19] [HIGH] the nightly mutation job is killed by its runner at 93-100 minutes, so the declared scope has had no aggregate score since 2026-09-09 even now that the run works~~ **CLOSED**
300. ~~[2026-09-13] [HIGH] `scope-check` never runs in CI: Actions checks a pull request out on a detached HEAD, so no branch names a work item and the step skips on every pull request~~ **CLOSED** (BDL-083 S3, verified 2026-10-20)
298. ~~[2026-09-13] [MEDIUM] a vacuity guard added in BDL-070 reads the live index while other tests in the same run rebuild it, and saw 57 edges of 365~~ **CLOSED**
296. ~~[2026-09-13] [MEDIUM] a layer rule reports an error and is counted inert in the same run, because liveness still reads own tags~~ **CLOSED**
293. ~~[2026-09-12] [MEDIUM] running the suite with `--cov` corrupts the project's own index, and 18 tests then fail with `database disk image is malformed`~~ **CLOSED** (ruled by the owner 2026-10-20, on 21 clean days)
290. ~~[2026-09-12] [MEDIUM] `beadloom reindex` is not idempotent across a fresh and a carried-forward index, and the layer rule's new population statement inherits the difference~~ **CLOSED** (BDL-083 S3, verified 2026-10-20)
289. ~~[2026-09-12] [HIGH] a self-scanning guard test reads mutmut's own mutated copy of the package, so the nightly mutation run reaches a verdict on 0 of 6544 mutants~~ **CLOSED**
286. ~~[2026-09-12] [MEDIUM] a review launch prompt can defeat the withholding it is meant to preserve, and nothing counts it~~ **CLOSED** (BDL-083 S3, verified 2026-10-20)
285. ~~[2026-09-11] [WITHDRAWN] a bead's scope appended by the documented command is silently ignored when its description already carries a `refs:` line~~ **CLOSED**
284. ~~[2026-09-11] [MEDIUM] an axis row is ruled by the axis a node first surfaced under, and three nodes ruled out as blast radius turned out to be the sites the fix had to reach~~ **CLOSED**
283. ~~[2026-09-11] [MEDIUM] `beadloom waves --parent` compares only READY beads, so it reports a clean wave for a bead that conflicts with one already running~~ **CLOSED**
282. ~~[2026-09-10] [CRITICAL] a virgin `init` leaves the Gate RED on the documents it just wrote, and the remediation the error names does not clear it~~ **CLOSED**
281. ~~[2026-09-10] [MEDIUM] the release version is stated in NINE places, and no command names that population — three instruments each check a disjoint part of it and none knows the others exist~~ **CLOSED**
276. ~~[2026-09-09] [MEDIUM] the ownership block's GitHub surface drops the caveat that says `unowned` is not a proof~~ **CLOSED** (BDL-083 S3, verified 2026-10-20)
274. ~~[2026-09-09] [MEDIUM] `beadloom waves` takes the beads to plan as an authored argument list, so a wave is planned over the population its caller happened to type~~ **CLOSED**
270. ~~[2026-09-09] [MEDIUM] four ways of misdeclaring `issue_log:` reach the same gate verdict as declaring none~~ **CLOSED**
267. ~~[2026-09-09] [MEDIUM] `issue-number check` returns a clean list over 2% of the log, because the leg that skips history never says how much of it it skipped~~ **CLOSED**
266. ~~[2026-09-09] [MEDIUM] a clean room has no `.git`, so a version attributed to `git` loses its subject and reddens the Gate at HEAD~~ **CLOSED**
265. ~~[2026-09-09] [MEDIUM] the graph is one file, so one writer per file is available here and is not taken~~ **CLOSED**
264. ~~[2026-09-09] [MEDIUM] a population literal is a derivable fact with two homes, and every node-adding bead pays three hand edits for it~~ **CLOSED**
262. ~~[2026-08-23] [MEDIUM] A virgin `setup-agentic-flow` leaves `config-check` red — four errors on a repository nobody has touched~~ **CLOSED**
261. ~~[2026-09-09] [HIGH] a wave shares more than its focus document — the graph the plan is derived from, and a test's population literals~~ **CLOSED**
237. ~~[2026-09-04] [MEDIUM] `bd merge-slot acquire --wait` does not wait, and cannot serialise agents that share one tracker identity~~ **CLOSED**
235. ~~[2026-09-03] [MEDIUM] the clean-room instruction names a fixed directory, so two agents in one wave build one room and both call it clean~~ **CLOSED**
194. ~~[2026-08-26] [HIGH] [External: bd 1.0.4] `bd merge-slot` is not an exclusion primitive — every agent is the same actor, and `release` is not owner-checked~~ **CLOSED**
182. ~~[2026-08-23] [HIGH] 🔴 `symbols_changed` is computed per node, so one changed file marks every pair of that node stale — and the only way through is bulk re-attestation~~ **CLOSED**
181. ~~[2026-08-23] [MEDIUM] Clean-room verification is the right technique and structurally cannot see a cross-bead interaction — nothing runs the combined tree until a human does~~ **CLOSED**
171. ~~[2026-08-22] [MEDIUM] Concurrent `bd create` shifts the id out from under the id written in the title — and the wrong dependency edge is then perfectly valid~~ **CLOSED**
165. ~~[2026-08-22] [LOW] External (steveyegge/beads): `bd create` costs one process per bead, so building a DAG of ~50 beads stalls~~ **CLOSED**
133. ~~[2026-06-15] [LOW] Per-worktree `beadloom.db` baseline causes mass false re-baseline when integrating parallel worktree waves~~ **CLOSED**
118. ~~[2026-06-02] recorded in the chronology only (BDL-041 F4.4); cited as evidence by the commit-gate medium~~ **CLOSED**

## Retired numbers

> Every other number this log has used. Written here so that `issue-number check` counts it as
> accounted for and the allocator never hands it out again. Text in the archive.

#1 #2 #3 #4 #5 #6 #7 #8 #9 #10 #11 #12 #13 #14 #15 #16 #17 #18 #19 #20 #21 #22 #23 #24 #25 #26
#27 #28 #29 #30 #31 #32 #33 #34 #35 #36 #37 #38 #39 #40 #41 #42 #43 #44 #45 #46 #47 #48 #49 #50
#51 #52 #53 #54 #55 #56 #57 #58 #59 #60 #61 #62 #63 #64 #65 #66 #67 #68 #69 #70 #71 #72 #73 #74
#75 #76 #77 #78 #79 #80 #81 #82 #83 #84 #85 #86 #87 #88 #89 #90 #91 #92 #93 #94 #97 #98 #99
#100 #101 #102 #103 #104 #105 #106 #107 #108 #109 #110 #111 #112 #113 #114 #115 #116 #117 #119
#120 #121 #122 #123 #124 #125 #126 #127 #128 #129 #130 #131 #132 #135 #136 #137 #139 #141 #142
#143 #144 #146 #150 #151 #152 #153 #154 #155 #157 #159 #164 #168 #169 #170 #172 #173 #174 #175
#177 #178 #180 #183 #185 #186 #187 #188 #189 #191 #192 #193 #195 #196 #198 #204 #207 #211 #212
#213 #214 #216 #219 #226 #227 #228 #231 #233 #234 #236 #238 #239 #240 #241 #243 #244 #245 #247
#248 #249 #250 #251 #252 #253 #254 #255 #256 #258 #259 #288
