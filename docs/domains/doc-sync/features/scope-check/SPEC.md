# Scope Check

The paths a commit stages, judged against the axes its work item declared: a node an axis
rules out of scope, or a bounded context no declared axis reaches.

**Source:** `src/beadloom/doc_sync/scope_check.py`

---

## Specification

### Purpose

`sync-check --staged` and the commit-scoped pre-commit hook already judge a commit by the
paths it stages. Neither compares those paths against the scope a human approved. This is
that comparison.

The unit is the WORK ITEM's axes and never the claimed bead's (CONTEXT Q2). The work item's
axes are what the human approved, and a bead may narrow freely inside them. A commit that
LEAVES the work item's axes means the approval no longer covers the change, which is exactly
the re-plan trigger. Comparing against the bead would fire on every legitimate cross-bead
commit inside one approved scope.

| Check | Fires when |
|-------|-----------|
| `outside-the-declared-axes` | a staged path's owning node is ruled out of scope by an axis, or sits in a bounded context no declared axis reaches |

### The rule was measured before it was chosen

An always-red check is an ignored check, and this repository holds the receipt:
`docs_audit.ignore` exists because a check that fired on everything was suppressed instead of
repaired. Two candidate rules were run against BDL-068's own `## Axes` table before either
was written.

| Rule | On this branch's three code commits | On the 155 commits before it that touch an owned path |
|------|-------------------------------------|--------------------------------------------------------|
| the path's node must be a node a kept row names | red on all three — 11, 5 and 6 paths | — |
| the bounded context the declared axes reach | silent on all three | 115 outside (74%) |

The first rule is red on commits the approval does cover, and the reason is a fact about the
section rather than about the rule: the table records what a change RANGES OVER, and the
surfaces the change IS are named in the `Derived by` field instead. The second is specific to
the work item's own work and still fires on three quarters of unrelated work, which is the
profile a signal has.

### The rule

A staged path is INSIDE the approval when either holds:

1. its owning node is named by a row kept in scope, or is a node the derivation ran over —
   the surfaces an answer was derived from are the surfaces the work item changes;
2. no row names its node, and its bounded context is one the declared axes reach — a sibling
   module in a context the work item already works in is inside the approval, and a context
   it never named is not.

It is OUTSIDE when a row names its node and every such row rules it OUT of scope, which is
the sharpest half because the person wrote "not this one", or when no declared axis reaches
its bounded context.

A node kept by one row and ruled out by another is KEPT: the person took it somewhere, and a
ruling elsewhere narrows that row's axis rather than refusing the node.

### The finding names which axis

A node an axis rules out is reported by that axis's name, each axis once in the order the
section meets it, beside the number of tables whose rows ruled the node out:
`` `axes-section`, which the axes `callers`, `branches` name in 2 table(s) and rule out of
scope ``. The remediation counts the rows when there are several — `` rule the 4 `callers`,
`branches` rows for `axes-section` into scope ``. Measured on BDL-083's RFC at `33a7a183`, four
rows of two tables named `callers`, `branches`, `callers`, `branches` before the axes were read
once, and the finding read as four axes where two ruled (BDL-UX #369). The value the finding
reads is `DeclaredScope.ruled_out`, a `Ruling` of the axes, tables and rows per node.

A node no row names is reported
against every axis the work item declared, each with the bounded contexts its kept rows
reach — `` outside every axis the work item declared — `callers` (application, cli, doc-sync,
onboarding) ``. Naming only that a path fell outside would leave the reader to re-derive the
table by eye.

### What is deliberately not reported

A path no node owns — a document, a test, a graph YAML — is not a call site and has no axis
to be outside of. It is counted in `ScopeVerdict.unowned` and stated beside the verdict,
never reported. A count that reads as a checked count is the false green this epic exists to
remove, and `CommitScope` already states the pairs it leaves to the push gate the same way.

### An undecided row neither widens nor narrows

A row carrying the derivation's half and no decision is not kept, so it cannot authorise a
commit, and it is not a ruling, so it does not condemn one. Its node falls to the
bounded-context clause like any other. The count travels on the verdict and is printed,
because `axis-without-a-scope-decision` already owns that fault and a second reporter of one
fault is a second thing to keep in step.

### The verdict states the axes it was judged against

BDL-UX #316. A section the reader took as zero rows put every owned path outside an approval
nobody wrote, and the verdict line named only the paths. Measured on 2026-10-21 at `ff7f4bcd`:
`beadloom scope-check --base origin/main` on BDL-083 printed `29 staged path(s) a node owns, 89
no node owns.` and 29 findings, against a section read as zero rows. After the reader learned
the section's subsections the same command prints

```
Declared axes (BDL-083, against origin/main (...)): 29 staged path(s) a node owns, 89 no node owns; axes read: 16 table(s), 884 row(s), 27 approved node(s).
```

and reports no path. The clause is always printed, zero included, by `ScopeVerdict.population()`,
so the hook's `Declared axes` line, the plain and porcelain output and the Gate's `scope-check`
summary all carry it; `--json` carries it as `axes_read: {tables, rows, approved}`.
`approved` counts the nodes a row keeps in scope, the set `beadloom waves` reports as approved.

A section that still reads as zero rows judges nothing. `reads_no_axes(document, section)` is
the reason, and it opens with `0 axes read:` and the same counts; the run is `NOT CHECKED`, the
Gate step is skipped with that reason, and the exit code is 0. Judging every owned path against
an empty approval would report each one, and a warning on every path is one nobody reads (the
class of BDL-UX #178). The section's own fault is the `empty-section` finding `axes-section`
reports.

### What decides ownership

Nothing here. Path ownership and node contexts arrive as mappings, resolved by
`beadloom.application.declared_scope` from the graph index, because this domain has no index
to ask — the same split `work-item-type` and `work-item-routing` already use.

## Interfaces

| Name | Purpose |
|------|---------|
| `declared_scope(section, *, document, target_nodes, node_contexts)` | What a `## Axes` section puts inside the approval |
| `check_commit_scope(paths, scope, *, ownership)` | The paths the scope does not cover |
| `DeclaredScope` | Kept nodes, derivation targets, rulings, contexts, the undecided count, and the tables and rows read |
| `Ruling` / `Ruling.of(rows)` | What the rows ruling one node out say: each axis once in the order first met, the tables and the rows that hold them |
| `ScopeVerdict` | The findings, the paths judged, the paths no node owns, the undecided rows, and the tables, rows and approved nodes the axes were read as |
| `ScopeVerdict.axes_read()` / `axes_read(tables, rows, approved)` | `N table(s), M row(s), K approved node(s)`, the one wording every surface prints |
| `reads_no_axes(document, section)` | Why a section read as zero rows is judged against nothing |
| `ScopeVerdict.population()` | The counts alone, for a caller that has already named the comparison |
| `ScopeVerdict.describe()` | `Judged against the declared axes: ` and that population |
| `OUTSIDE_THE_DECLARED_AXES` | The check's name |

`population()` was split out of `describe()` because two callers render one count and only one
of them needs the subject named. `ScopeRun.describe()` already opens by naming the work item
and the scope, and before the split its line read
`Declared axes (BDL-068, staged): Judged against the declared axes: ...`. That line is printed
at every commit by the hook, so the stutter was not cosmetic. Two renderings of one count
would have been the alternative, and two renderings can disagree.

**How large the unreported half is.** Measured over the eleven commits of `features/BDL-068`
at `b7c9476..8b40417`: 52 paths, of which 11 are owned by a node and 41 are not, and 0
findings. So the exempt set is not an authored list of paths — it is *the paths no node owns*,
derived from graph ownership, which is why it cannot drift out of step with the graph. It is
also four paths in five, and the count beside the verdict is the only thing that says so.

## Tests

- `tests/acceptance/doc-sync/scope-check/declared_axes.feature` — the scenarios.
- `tests/acceptance/doc-sync/scope-check/commit_gate_verdict.feature` — what the gate says it
  compared.
- `tests/test_a_commit_is_judged_against_the_declared_axes.py` — the cases.
- `tests/test_the_commit_gate_states_what_it_compared.py` — the exempt set, kept executable
  over the commits the decision was taken on.
- `tests/acceptance/doc-sync/scope-check/the_verdict_states_the_axes_it_read.feature` and
  `tests/unit/doc_sync/scope_check/test_the_verdict_states_the_axes_it_read.py` — the axes the
  verdict was read against, and the zero-row reason.
