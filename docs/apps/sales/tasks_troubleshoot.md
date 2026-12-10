# Sales task test troubleshooting

This note records the failures found while running
`pytest apps/sales/tests/tasks/ -v` and the fixes applied. The run collected 26
tests and reported four failures across cleanup and order-lifecycle tasks.

## Expired audit-event cleanup

`purge_expired_audit` tried to delete old `AuditEvent` rows one at a time with
`event.delete()`. `AuditEvent` is immutable and explicitly rejects individual
deletes, so the task swallowed the exception and returned `deleted: 0`.

The task now selects a bounded, oldest-first batch of expired sales-event IDs,
then deletes those rows with a queryset bulk delete. This uses the intended
retention-cleanup path while leaving other applications' audit events intact.

## Soft-deleted customer cleanup

`purge_soft_deleted` included sales order lines, reservations, customer
contacts, notes, and cancellations, but omitted `Customer`. As a result, an
old soft-deleted customer was never considered and the returned per-model
count was zero. `Customer` is now included in the purge list.

## Reservation TTL task

`expire_reservation_ttl_for_order` called
`ReservationReleaseService.release_order_reservations(actor=None, ...)`.
That user-facing release service requires an authenticated actor, so the
background task failed with `AuthenticationError`.

The task now uses `ReservationExpiryService`, which supports system-triggered
expiry without a user actor. It processes only active reservations for the
requested order whose `expires_at` is in the past, and returns the count under
`expired`. Expired reservations receive the `expired` status; unexpired ones
remain active. The task tests were updated to verify both outcomes.

## Unknown order IDs

Sales orders use integer primary keys. An unknown-order test supplied a UUID
string, and filtering directly with it raised a `ValueError` rather than
returning the task's expected `not_found` result. The task now converts the
input with the model's primary-key field and treats invalid values as missing
orders. A missing `order_id` still raises `ValueError`.

## Validation

- Initial run: `pytest apps/sales/tests/tasks/ -v` — 4 failed, 22 passed.
- Final run: `pytest apps/sales/tests/tasks/ -q --tb=short` — all 27 tests
  passed, including a new check that unexpired reservations are preserved.
- `git diff --check` for the task implementation and related test — passed.

The initial test output also reported that `test_stockflow_db` already
existed; the final run completed without that message. The final output
contained only the existing `pythonjsonlogger` deprecation warning.
