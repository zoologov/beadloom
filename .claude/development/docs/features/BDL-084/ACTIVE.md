# ACTIVE: BDL-084 — Stop-line: a slice has a boundary, red is fixed at the cause, debt lives in a ledger

> **Last updated:** 2026-10-27
> **Phase:** Development

---

## Current Bead

**Bead:** none claimed — BEAD-01 (`beadloom-55xq`) and BEAD-03 (`beadloom-7akb`) are the first ready beads and are blocked by BDL-083's S4 PR bead `beadloom-7bi4` until that merge; the order within S1 comes from `beadloom waves` on `features/BDL-084`.
**Goal:** land the stopping rule in the shipped flow, both sides, each part checked by Beadloom.
**Done when:** the five slice PRs are merged and the MAJOR release is verified on the downloaded wheel.

## Progress

- [x] PRD, RFC, CONTEXT and PLAN approved by the owner (2026-10-27)
- [x] Parent bead `beadloom-ryfg` and 34 sub-beads created as one plan (41 edges), the PLAN's Tracker cells filled, every bead's `refs:` set from the RFC Axes rows of its slice
- [ ] BDL-083's S4 merge; then `git switch -c features/BDL-084` off `main`, `beadloom waves` over S1, the first dev bead launched

## Results

| Bead | Status | Details |
|------|--------|---------|
| `beadloom-55xq` | blocked | BEAD-01, S1 dev: the ledger keys and refusals; blocked by `beadloom-7bi4` |
| `beadloom-1m7x` | blocked | BEAD-02, S1 dev: the Gate leg `ledger` |
| `beadloom-7akb` | blocked | BEAD-03, S1 dev: the credo, carried; blocked by `beadloom-7bi4` |
| `beadloom-ryfg` | in progress | the epic |

## Notes

- 2026-10-27: the work item created by `/task-init` after BDL-UX #511 and ROADMAP item 15; the Explore role derived 29 axis targets over 32 nodes in seven bounded contexts (RFC Axes); the owner approved every document and decided Q1–Q4 and Q6 (Q5 at the first incident). The report page for the owner: `scratchpad/bdl084-principles.html` (artifact Qnp7yKP7NRkvkp25m8tdJc).
- The PLAN carries the boundary block its own S2 ships, by hand until then: members are this PLAN's beads; regressions in; budget 3 findings per slice; wip 5; a finding from a hand-off goes to the ledger unless it is a regression of this epic's own work.
