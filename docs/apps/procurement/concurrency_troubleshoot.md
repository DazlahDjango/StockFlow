# Procurement concurrency troubleshooting

This document records the concurrency failures from the procurement test run,
their causes, and the fixes applied.

## Approval decisions could both succeed

The simultaneous-approval test produced two `"approved"` results instead of
one success and one rejection. `act_on_approval()` checked the status on the
caller-provided `Approval` instance. Both worker threads shared a stale
instance that still appeared pending, so both passed the pending-state check.

The service now reloads the approval within its atomic transaction using
`select_for_update()` before checking its state. The first worker locks and
approves the row; the next worker waits, reloads the committed state, and
cannot approve the record a second time.

## Concurrent sequence creation raised integrity errors

When multiple workers requested the same default sequence for the first time,
each could observe that no sequence existed and attempt to insert one. The
unique constraint prevented duplicates, but the losing requests surfaced
`IntegrityError`. In the persisted-counter test, the failed workers also meant
the expected five increments were not completed.

Sequence lookup and creation now use `get_or_create()` on a
`select_for_update()` queryset inside the existing atomic transaction. This
handles the race on the unique sequence key; once the row exists, its lock
serializes counter updates so each caller receives a distinct number and the
next value advances for every successful issue.

## The reversal-underflow test did not reach the failure condition

The test posted a receipt for four units, then reversed those same four units.
The resulting received quantity is zero, which is valid; the test's expectation
that reversal should fail did not match its setup.

The test now lowers the order line's received quantity to three after posting
the four-unit receipt. Reversing four would then produce a negative quantity,
so `reverse_goods_receipt()` must raise `ProcurementReceiptError`. The test
also confirms that the order-line quantity and receipt status remain unchanged
after the rejected reversal.

## Test commands and results

Run the concurrency tests:

```powershell
pytest apps\procurement\tests\test_concurrency -v
```

Result: **9 passed**.

Run the complete procurement suite:

```powershell
pytest apps\procurement\tests -v
```

Result: **260 passed**. One existing `pythonjsonlogger` deprecation warning was
reported; it did not fail the suite.
