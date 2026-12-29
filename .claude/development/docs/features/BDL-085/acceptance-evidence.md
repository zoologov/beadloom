# ORD-17 acceptance evidence

BEAD-10 used a disposable shop, the approved order-counting fixture
and both client orders. A test host performed writes. Only the
synthetic scenario and its repeatable checks are described here.
This does not qualify a production installation or a real client.

## Executable checks

The [bound scenario](../../../../../tests/acceptance/application/work-flow/order_journey.feature)
and [step definitions](../../../../../tests/acceptance/steps/application/work-flow/test_order_journey_steps.py)
exercise the [handoff specification](hand-off.feature) through alternating
CLI and MCP calls. The [fixture](../../../../../tests/support/order_journey.py)
runs the regression on real Git revisions. The program and test inputs are
fixed by the harness. A submitted client program is never executed.

- A returns 3 for paid 7, pending 7 and cancelled 9. The next writer must
  accept checkpoint 12 before reproducing the failure. A saved request
  from the old lease returns `stale_claim`.
- B returns 2 for the regression but 0 instead of 1 for a separate refunded
  order. Review requests R1. The coordinator reopens the original tasks.
  A new Dev read recovers R1 and the changed paths at B before claiming.
- C returns `[2, 1, 0, 0]` for the regression, a refund, a cancellation
  and an empty input. Both review decisions survive. A missing remote head
  returns `stale_head`. The right head with a pending suite returns
  `protected_check:suite`. Refusals compare tracker rows and comments,
  documents, journal state, project records and Git HEAD. Authorised replay
  after success returns the same receipt and leaves one completion marker.

Run from the checkout with Git, Node and the test dependencies. For the
installed check use a new temporary directory. The offline conversion kit
is intentionally absent from the wheel.

```bash
.venv/bin/python -m pytest -q tests/acceptance/steps/application/work-flow \
  tests/integration/application/work tests/integration/services/commands/test_work*.py
sandbox=$(mktemp -d)
uv build --wheel --out-dir "$sandbox/dist"
uv pip install --no-deps --target "$sandbox/installed" "$sandbox"/dist/*.whl
PYTHONPATH="$sandbox/installed:$PWD" .venv/bin/python -m tests.support.installed_orders \
  "$sandbox/orders" --console "$sandbox/installed/bin/beadloom"
```

The [installed driver](../../../../../tests/support/installed_orders.py)
writes a trace per route and compares every decision including the refusal
reason, checkpoint, missing evidence and next action. The projects are
created independently. The CLI uses Python without installed hooks. The MCP
stdio route uses Node, a detached linked checkout and a custom hooks
directory. Each invocation gets a new connection. Actor order is reversed.

## Other process and refusal cases

The [process specification](agent-flow.feature) and handoff tables are the
approved intent. The following bindings exercise the behaviour. The draft
tables themselves are not counted as executed tests.

| Contract | Executable evidence under `tests/` |
|---|---|
| Four verbs, guidance, scoped reads, forged or stale context and transport parity | `integration/services/commands/test_flow_{discovery,inspection,resume}.py`, `test_work_{protocol,actions,refusals,processes}.py` |
| Both planning routes, rejected decisions, interrupted writes, replay and one graph | `integration/application/work/test_{planning_authority,activate_approved_work}.py`, `integration/infrastructure/work_host/test_work_journal.py` |
| Partial checkpoint, competing recipients, retired claim, changed checkout, authority loss | `integration/application/work/test_assignment_transfer.py`, `integration/services/bd_seam/test_managed_handoff.py` |
| ROADMAP and Issues on full and small routes, failed index write, hidden findings, conflicting priorities | `integration/application/work/test_project_records.py`, `acceptance/application/work-flow/project_records.feature` |
| Eight control combinations, direct writes, retired workers, forged output and missing protection | `integration/services/commands/test_flow_admission.py`, `test_workspace_write_confinement.py`, `integration/application/work/test_{isolated_dispatch,container_retirement,protected_target}.py` |
| Independent review, overdue checkpoint, repair budget, stale proof, Gate and protected checks | `integration/application/work/test_role_*.py`, `test_protected_acceptance.py`, `test_order_journey.py` |
| One-time conversion, old credentials, backup corruption, refusal, replay, and client configuration preservation | `integration/application/work/test_work_migration.py`, `integration/services/commands/test_neutral_installation.py`, [offline rehearsal](tracker-evidence.md#offline-conversion-and-recovery) |

Synthetic checks cannot assert issuer ownership on the live target.
The operator still has to resolve the existing migration inventory and
verify the protected target before activation. A green local Gate must
never be used as evidence that those gaps are closed.

## Test accounting

The [collection check](../../../../../tests/self_check/process/test_approved_workflow_cases.py)
compares all 54 titles and 137 expanded cases, including 21 hand-off and
116 process examples. It checks row values and multiplicity. Run the
bound scenarios too. Treat a missing binding, omitted environment or
skipped required case as a gap. The fixture cannot replace [live acceptance](TRANSITION-PLAN.md#7-accept-the-live-workflow-on-a-new-task).
