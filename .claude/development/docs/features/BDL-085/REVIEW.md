# BDL-085 independent review

This record covers the local BEAD-11 implementation reviewed on
2026-12-17. It does not approve any later revision, conversion or
publication. Verify the latest independent decision, identity and
candidate for each assignment. See [issue 548](../../../BDL-UX-Issues.md).

## First decision, 2026-12-17

The reviewer required changes on `beadloom-z99a` after three critical and
six major findings. The first decision remains part of the task history.

## Findings and follow-up checks

| ID | Reproduction | Required result | Follow-up |
|---|---|---|---|
| C1 | Revoke the real sender grant during an offer. The seal exists but neither party can advance. | A verified writer can finish or recover both forms of offer without reviving the old grant. | R1 |
| C2 | Migrate after Dev finishes. The round changes but Dev stays closed without a current proof. | Every staged graph can reach completion under the new authority with the same task IDs. | R2 |
| C3 | Interrupt publication inside the staged journal, before and after the latch commit. | No ordinary access before activation. Restart reconciles the same latch and payloads. | R2 |
| M1 | A maintainer's authenticated recovery read reports `not_recipient`. | Re-offer a frozen snapshot without pairing two identities or exposing private notes. | R1 |
| M2 | Retry an identical creation with another request ID. The host reports `stale_version`. | Return the original binding only for the same authorised intent. | R4 |
| M3 | A documentation change after approval has no available re-review transition. | Invalidate old results and recheck the changed bytes on the same assignments. | R1 |
| M4 | Project and role instructions disappear from a scoped read that grants a claim. | Issue the applicable instructions, sources and digest with the receipt on both transports. | R4 |
| M5 | Only two of 54 approved scenario or outline titles appeared in the acceptance tree. | Preserve titles and verify the behaviour of all 137 expanded cases, recording unavailable environments. | R2, R3, R4, R5 |
| M6 | The current reference still advertises ACTIVE writes and retired setup commands. | Match the shipped read-only hook, options and client-neutral commands. | R4 |

Supplementary coordinator probes on a disposable shop before repair found
that a test provider could supply a self-consistent publication lacking a
role and all of its proofs. The Gate accepted each omission and an empty
test identifier. A change to a mandatory duty did not change the policy
digest. A pre-conversion project had no workflow verdict. R3 covers these
conditions. They concern verification of a provider response. The probes
did not show an ordinary client issuing trusted evidence.

## Second decision and verification

The independent re-review passed after corrections R1–R5. A subsequent
documentation correction aligned guard help with the observed exit
codes. The binding check covers the 54 approved titles and all 137
expanded cases in the [synthetic regression suite](acceptance-evidence.md#test-accounting).
These historical checks leave [issues 540 and 545](../../../BDL-UX-Issues.md)
open for live verification. Review the [selected release](TRANSITION-PLAN.md#5-prove-a-single-delivery-candidate)
on its own complete revision before making an integration decision.
