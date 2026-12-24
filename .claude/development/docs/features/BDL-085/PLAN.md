# PLAN: BDL-085 — One task across agent environments

> **Status:** Approved
> **Created:** 2026-12-16
> **Approved:** 2026-12-16

## Epic Description

Implement the [contract](RFC.md) behind one command family. Start with
observable read-only behaviour. Enable mutations only after verifying all
three controls. Ship a single project-wide conversion in a major release
after recovery and acceptance have been demonstrated. Keep the existing
installation usable while building the new version.

## Dependency DAG

```mermaid
graph TD
    B01[01 Discovery] --> B02[02 Resume]
    B02 --> B03[03 Isolation and authority]
    B03 --> B04[04 Journal and planning]
    B04 --> B05[05 Transfer]
    B05 --> B06[06 Project records]
    B06 --> B07[07 Review and Gate]
    B07 --> B08[08 CLI and MCP]
    B08 --> B09[09 Migration]
    B09 --> B10[10 Test] --> B11[11 Review] --> B12[12 Documentation]
```

**Critical path:** BEAD-01 through BEAD-12. Test also depends directly on every
Dev assignment. Use sequential waves because the commands, journal and policy
share state. Every development assignment includes its own tests and checks.

## Beads

| ID | Tracker | Name | Priority | Depends On |
|----|---------|------|----------|------------|
| BEAD-01 | `beadloom-odvo` | dev — Command discovery and templates | P0 | - |
| BEAD-02 | `beadloom-ct2e` | dev — Resume by key or assignment | P0 | 01 |
| BEAD-03 | `beadloom-zv7s` | dev — Guarded authority and isolated execution | P0 | 02 |
| BEAD-04 | `beadloom-48b3` | dev — Journal and planning decisions | P0 | 03 |
| BEAD-05 | `beadloom-a51h` | dev — Tracker and reliable hand-off | P0 | 04 |
| BEAD-06 | `beadloom-elgg` | dev — Mandatory ROADMAP and Issues | P0 | 05 |
| BEAD-07 | `beadloom-kc5g` | dev — Roles, review and protected acceptance | P0 | 06 |
| BEAD-08 | `beadloom-3zhx` | dev — Shared CLI and MCP operations | P0 | 07 |
| BEAD-09 | `beadloom-jrup` | dev — One migration and retirement of client setup | P0 | 08 |
| BEAD-10 | `beadloom-csyd` | test — Acceptance and regression verification | P0 | 01, 02, 03, 04, 05, 06, 07, 08, 09 |
| BEAD-11 | `beadloom-z99a` | review — Independent decision on the final candidate | P0 | 10 |
| BEAD-12 | `beadloom-c37j` | tech-writer — Guides, release and recovery documentation | P0 | 11 |

## Bead Details

### BEAD-01: Command discovery and templates

**Priority:** P0
**Depends on:** -
**Blocks:** BEAD-02, BEAD-10

**What to do:** Expose the four commands, read-only discovery, JSON and human output, common role obligations and nine neutral templates. Validate selectors. Report missing controls and refuse all writes until trusted activation.

**Done when:**
- [ ] The assigned behaviour has reproducible evidence, including refusals.
- [ ] The tracker and working record agree on results, omissions and next action.

refs: cli-commands, application, doc-templates, flow-config, work-item-routing

### BEAD-02: Resume by key or assignment

**Priority:** P0
**Depends on:** 01
**Blocks:** BEAD-03, BEAD-10

**What to do:** Resolve explicit metadata, approved scope, blockers, current evidence and next action by ID from a clean caller. Detect missing tracker, root conflicts and unverified ownership. Withhold review material. Reproduce issue 540 without client files.

**Done when:**
- [ ] The assigned behaviour has reproducible evidence, including refusals.
- [ ] The tracker and working record agree on results, omissions and next action.

refs: mcp-server, bd-seam, application, active-table, declared-scope, doc-roots, review-brief

### BEAD-03: Guarded authority and isolated execution

**Priority:** P0
**Depends on:** 02
**Blocks:** BEAD-04, BEAD-10

**What to do:** Implement authenticated host binding, all three control checks, workspace confinement, revocation and protected target verification. Prove denial from workers and their children. Never accept client-supplied authority.

**Done when:**
- [ ] The assigned behaviour has reproducible evidence, including refusals.
- [ ] The tracker and working record agree on results, omissions and next action.

refs: application, flow-guards, ci-gate

### BEAD-04: Journal and planning decisions

**Priority:** P0
**Depends on:** 03
**Blocks:** BEAD-05, BEAD-10

**What to do:** Implement versioned requests, intent and effect recovery, receipts, approvals by digest and full and small planning routes. No allocation before terminal approval. Test crash recovery with a disposable store.

**Done when:**
- [ ] The assigned behaviour has reproducible evidence, including refusals.
- [ ] The tracker and working record agree on results, omissions and next action.

refs: application, work-item-routing, flow-guards

### BEAD-05: Tracker and reliable hand-off

**Priority:** P0
**Depends on:** 04
**Blocks:** BEAD-06, BEAD-10

**What to do:** Bind the approved graph once. Claim, checkpoint, project ACTIVE, freeze, accept and withdraw with verified read-back. Reuse the earlier issue 540 reproduction. Race disconnected and concurrent clients.

**Done when:**
- [ ] The assigned behaviour has reproducible evidence, including refusals.
- [ ] The tracker and working record agree on results, omissions and next action.

refs: application, active-table, bd-seam, declared-scope, wave-plan

### BEAD-06: Mandatory ROADMAP and Issues

**Priority:** P0
**Depends on:** 05
**Blocks:** BEAD-07, BEAD-10

**What to do:** Bind outcomes, allocate numbered records, regenerate the index and reconcile checkpoint observations. Exercise empty and partial writes. Preserve historical IDs and refuse inconsistent closure.

**Done when:**
- [ ] The assigned behaviour has reproducible evidence, including refusals.
- [ ] The tracker and working record agree on results, omissions and next action.

refs: application, issue-numbers, doc-roots, doc-templates, ci-gate

### BEAD-07: Roles, review and protected acceptance

**Priority:** P0
**Depends on:** 06
**Blocks:** BEAD-08, BEAD-10

**What to do:** Run verified waves and review rounds, rework and role completion. Bind obligations and checks to the candidate. Verify one item receipt, independent review and protected integration without a cyclic CI prerequisite.

**Done when:**
- [ ] The assigned behaviour has reproducible evidence, including refusals.
- [ ] The tracker and working record agree on results, omissions and next action.

refs: application, review-brief, role-duties, role-map, wave-plan, ci-gate

### BEAD-08: Shared CLI and MCP operations

**Priority:** P0
**Depends on:** 07
**Blocks:** BEAD-09, BEAD-10

**What to do:** Route every authorised command to one application service. Compare CLI and MCP outcomes for all actions, malformed inputs and denied writes. Keep old handlers outside the new workflow.

**Done when:**
- [ ] The assigned behaviour has reproducible evidence, including refusals.
- [ ] The tracker and working record agree on results, omissions and next action.

refs: cli-commands, mcp-server, mcp-tools, flow-composer, role-composer

### BEAD-09: One migration and retirement of client setup

**Priority:** P0
**Depends on:** 08
**Blocks:** BEAD-10

**What to do:** Implement an offline preview, verified backup and restore, conversion and one activation on fixtures. Retire managed vendor files and repair paths. Verify untouched human content. Leave live cutover pending independent evidence.

**Done when:**
- [ ] The assigned behaviour has reproducible evidence, including refusals.
- [ ] The tracker and working record agree on results, omissions and next action.

refs: agent-prime, agentic-flow-setup, flow-config, flow-manifest, guard-hooks, role-adapters, tool-reach, composed-core, config-check, doc-roots

### BEAD-10: Acceptance and regression verification

**Priority:** P0
**Depends on:** 01, 02, 03, 04, 05, 06, 07, 08, 09
**Blocks:** BEAD-11

**What to do:** Bind the process and transfer cases to executable fixtures. Test the installed package in unrelated projects, both client orders and CLI-only and MCP-only. Verify interrupted recovery and denied access. Report unavailable environments.

**Done when:**
- [ ] The assigned behaviour has reproducible evidence, including refusals.
- [ ] The tracker and working record agree on results, omissions and next action.

refs: application, ci-gate, cli-commands, mcp-server

### BEAD-11: Independent decision on the final candidate

**Priority:** P0
**Depends on:** 10
**Blocks:** BEAD-12

**What to do:** Use an independent principal and a filtered brief. Validate scope, migration and restoration, fail-closed behaviour, cross-client parity and documented omissions. Recheck any changed candidate.

**Done when:**
- [ ] The assigned behaviour has reproducible evidence, including refusals.
- [ ] The tracker and working record agree on results, omissions and next action.

refs: review-brief, ci-gate

### BEAD-12: Guides, release and recovery documentation

**Priority:** P0
**Depends on:** 11
**Blocks:** -

**What to do:** Publish accurate user guidance in the candidate, including the public API change list, upgrade prerequisites and recovery procedure. Reconcile project records and re-run review and checks on changed bytes. Release requires a separate decision.

**Done when:**
- [ ] The assigned behaviour has reproducible evidence, including refusals.
- [ ] The tracker and working record agree on results, omissions and next action.

refs: doc-templates, agent-prime, cli-commands

## Existing work and delivery

- BEAD-02 and BEAD-05 provide the proof for `beadloom-6wn4`. Reproduce the
  original failure first. Keep it open until creation, resume, checkpoint and
  retry agree in a fresh client. Reuse `beadloom-bdnv` for ambiguous lookup.
- BEAD-05 reuses the writer and projection requirements in `beadloom-76fp`,
  `beadloom-v0z5` and `beadloom-8etx`. BEAD-06 and BEAD-07 cover the
  project record checks tracked in `beadloom-9yny`.
- BEAD-09 reuses `beadloom-nxiy`, `beadloom-94ow` and `beadloom-wrst`.
  Preserve their history. Do not duplicate their acceptance records or change
  their parent work items.
- Verify every release condition in the [flow](agent-flow.md#release-criteria).
  An untested host, a skipped required check or a failed recovery rehearsal
  prevents release. Live migration and publishing are separate operations.

### Preparation requested on 21 December

The owner ended the external client study. Continue the approved
transition plan under the existing epic. The first two tasks are preparatory.

| Tracker | Scope | Deliverable |
|---|---|---|
| `beadloom-t2qe` | Steps 2 and 3, including issue 439 | Account for every changed and new path, reconcile packages, separate adjacent work and flag policy and release blockers. |
| `beadloom-b3qx` | Independent WorkHost for issue 545 | Compare locations and map remaining engineering and qualification work. No provisioning. |
| `beadloom-jcu6` | Issue 545 | Reproduce and correct completion after a confirmed protected squash. Verify a fresh read and a single effect. |
| `beadloom-j5k0` | Version and issue 555 | Draft a two-file RFC proposal for the exact changes beyond the original axes. |
| `beadloom-cjx4` | Separate review | Verify the proposed scope, source changes and regressions without granting approval for the rest of the delivery. |
| `beadloom-thy5` | Issue 555, initialized project | Test and repair the document-root reader for malformed flow input. |
| `beadloom-sa7s.27` | Issue 555, signature | Handle failure during serialization in the same function and update the RFC proposal. |
| `beadloom-sa7s.28` | Issue 555, configuration | Handle built-in tag failures and reject invalid schema before writing guidance. |
| `beadloom-ioq9` | Package verification | Test the three issue 555 corrections on installed private builds, including safe refusal, unchanged input and recovery. |
| `beadloom-k9k9` | Separate code review | Verify the initialized-project fix and its tests after package verification. |
| `beadloom-bvtq` | Review follow-up | Separate protection from repair eligibility and handle construction failure. |
| `beadloom-hdbo` | Review follow-up | Check size, root shape and safe refusal before legacy issue allocation. |
| `beadloom-m5jz` | Review follow-up | Extend the same signature delta to malformed mappings and overflow. |
| `beadloom-ffjd` | Second repair verification | Test all three corrections together, check archives again and repeat separate reviews. |

The initial two preparation tasks do not authorise deployment. The owner
subsequently selected a separate Linux VPS, requested the scope addendum
and authorised the same-function serialization repair and re-review.
Keep approval of the release revision separate.

### Protected completion and release preparation

Continue `beadloom-jcu6` using one changing target for admission,
submission, recovery and the next authenticated read. The separate
archive comparison is offline and cannot grant publication.

| Tracker | Scope | Deliverable |
|---|---|---|
| `beadloom-0gee` | Release preparation | Offline comparison of exact candidate archive bytes. |
| `beadloom-khnv` | Release preparation | Exercise trusted inputs and rejected archive pairs. |
| `beadloom-u8t6` | Release preparation | Independently review the archive comparison. |
| `beadloom-vejs` | Issue 545 | Verify completed state, denial and retry on changing evidence. |
| `beadloom-fjun` | Issue 545 | Independent review of the squash recovery change. |
| `beadloom-f4v9` | Delivery | Reconcile docs, inventory and the private rebuild. |
| `beadloom-ul7d` | Archive review follow-up | Reject help mixed with verification arguments. |
| `beadloom-id5n` | Archive tests | Repeat successful and unsuccessful comparisons before re-review. |
| `beadloom-pqc0` | Issue 545 review follow-up | Verify the existing merge and issue evidence for later reads after the original credential expires. |
| `beadloom-sa7s.29` | Issue 545 review follow-up | Refuse a missing or duplicated marker and an inconsistent final receipt. |
| `beadloom-cxs7` | Recovery verification | Check the additional negative cases, fresh processes, delayed reads on a synthetic clock and protected replay before re-review. |

### WorkHost request cost and private delivery inputs

The owner requested fewer API calls during reads and recovery with all
mandatory protections intact, before and after measurements, regression
coverage and independent review. Prepare the private distributions in
parallel. Preserve the existing release gates and active installation.

| Tracker | Scope | Deliverable |
|---|---|---|
| `beadloom-syok` | WorkHost | Measure the original API calls and timing. |
| `beadloom-aro7` | WorkHost | Reduce redundant observations within a single operation. |
| `beadloom-3hjt` | WorkHost | Repeat timing and refusal checks against the revised host. |
| `beadloom-3v6s` | WorkHost | Independent review of trust boundaries and recovery. |
| `beadloom-lmhn` | Release preparation | Compare private archive inputs against an explicit Git revision. |
| `beadloom-j3jk` | Release preparation | Test the archive source check in an isolated Git project. |
| `beadloom-rfti` | Release preparation | Independent review of release input verification. |
| `beadloom-89xy` | Delivery | Update the service guide, measurements and delivery inventory. |
| `beadloom-zuht` | Archive follow-up | Reject inconsistent executable flags, ambiguous versions and damaged archive streams. |
| `beadloom-d85a` | Archive follow-up | Repeat the private checks and re-review the new inputs. |
| `beadloom-ugmd` | WorkHost review follow-up | Recheck authority after enrolment, handle late markers and exercise expiry against the actual fixture clock. |
| `beadloom-7834` | WorkHost tests | Repeat the same measurement and refusal scenarios after the change. |
| `beadloom-u4nc` | WorkHost | Check whether separate channels can avoid an increase in confirmation requests without losing evidence. |
| `beadloom-sczw` | WorkHost tests | Repeat the comparison with both channel configurations. |
| `beadloom-n3q7` | WorkHost review | Independently verify separate authority and fresh observations in the follow-up. |
| `beadloom-bfnu` | Delivery | Enforce the two precise release deltas under the reviewed RFC |
| `beadloom-ie37` | WorkHost | Prepare a fail-closed operator configuration for the separate Linux WorkHost |
| `beadloom-h8ik` | Delivery | Verify exact delivery scope and surface consumers |
| `beadloom-r0nb` | WorkHost | Verify the offline Linux WorkHost configuration |
| `beadloom-do6h` | Delivery | Review enforcement of the narrow delivery scope |
| `beadloom-bmdw` | WorkHost | Review the independent Linux WorkHost operator inputs |
| `beadloom-mjwx` | Delivery | Reconcile the delivery scope and WorkHost operator evidence |
| `beadloom-fcr5` | Review release | Resolve reviewer identity and latest decisions on linked work. |
| `beadloom-3j8e` | Delivery inventory | Inspect 256 tests, graph files, contracts and build inputs. |
| `beadloom-2u2n` | Delivery inventory | Inspect the remaining 230 documentation, policy, operator and adjacent paths. |
| `beadloom-7jq9` | Review release | Verify reviewer identity, attribution and chronological order. |
| `beadloom-jafq` | Review release | Review the identity fix independently. |
| `beadloom-ahyh` | Review release | Align the specification and usage guidance with the reviewed behaviour. |
| `beadloom-5qo4` | Delivery inventory | Prepare a complete selected Git tree outside the checkout. |
| `beadloom-m3nu` | Delivery inventory | Reconcile the exact path manifest and both private distributions. |
