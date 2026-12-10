# Sales integration and concurrency troubleshooting

This note records the integration and concurrency failures found while
completing the sales backend test suites, the changes made, and why those
changes were needed.

## Integration test setup

The integration and concurrency fixtures used catalog fields from an older
model version. `Category`, `Product`, and `UnitOfMeasure` now use `status`;
products also use `lifecycle_stage`, and units of measure use
`UnitOfMeasureType`. Fixture creation was updated to use the current catalog
constants and fields instead of `is_active` and the obsolete UOM type.

One integration flow also created a second product using `is_active=True` and
used `ReservationStatus` without importing it. The product fixture now uses
`CatalogStatus.ACTIVE` and `ProductLifecycleStage.ACTIVE`, and the test imports
`ReservationStatus`.

## Confirmation and reservations

Orders default to `ReservationPolicy.ON_CONFIRM`, but confirmation previously
only validated availability and changed the order status. It never invoked the
reservation service. As a result, downstream fulfillment had no reserved
lines, and inventory's reserved balance did not change.

Confirmation now applies `ReservationCreationService.reserve_on_policy` for
the `ON_CONFIRM` policy when availability processing is enabled. The
confirmation audit event is recorded immediately after the confirmation
transition. The `skip_availability` path remains available to callers that
explicitly bypass availability processing.

The following imports were added to the confirmation service to make this
flow explicit:

- `ReservationPolicy` to limit automatic reservation to the confirmation
  policy.
- `ReservationCreationService` and `ReservationPolicyService` to delegate
  reservation creation and resolve the order's configured policy.

The availability query previously subtracted both `StockBalance.quantity_reserved`
and all sales reservations. A sales reservation with a linked
`StockReservation` is already reflected in that inventory balance, so counting
it a second time understated availability. The sales-only deduction now
includes only reservations without a linked inventory reservation; unmirrored
sales reservations continue to be accounted for.

## Dispatch, issue posting, and reversal

Order lines can rely on the order's warehouse without setting a warehouse
individually. Dispatch previously skipped such lines. It now resolves the
warehouse from the line first and falls back to the order warehouse.

Dispatch passed strings such as `"sales_dispatch"` as a movement reason.
Inventory expects a tenant-owned `StockMovementReason` model instance, not an
arbitrary string. Those string arguments were removed from the dispatch,
fulfillment integration, and return-restock posting calls; the descriptive
context remains in the movement note. The reversal service also stops copying
an original movement's reason onto an inverse movement, because its movement
type may differ from the original reason's configured type.

Posting an issue reduced on-hand stock, but dispatch did not commit the
matching inventory reservation or update the sales reservation. Dispatch now
commits the inventory reservation against the posted movement, marks the
sales reservation consumed, and reduces the line's reserved quantity. The
added imports for this work are `InventoryStockReservation`,
`InventoryReservationService`, `Reservation`, and `ReservationStatus`.

Reversals were recorded as neutral movements, which did not restore or remove
stock from the balance. `ReversalService` now posts a compensating receipt for
an outbound movement and an issue for an inbound movement, using the reversal
reference type. It rejects neutral movements that have no inbound or outbound
effect to reverse.

## Returns

Return requests may refer to a delivered dispatch. The dispatch queryset's
`active()` helper excludes terminal statuses, including delivered, so using it
made a valid dispatch appear missing. The lookup now remains tenant-scoped
and uses the default non-deleted manager, but does not filter out delivered
dispatches.

## Concurrency test setup

- The disjoint-stock reservation test created a balance for its second
  product but did not request the `stock_balance` fixture for its first
  product. That left the first product with zero on-hand quantity and caused
  a legitimate insufficient-stock error. The fixture is now part of the test
  setup.
- Worker threads left their Django database connections open, which could
  prevent the test database from being torn down. The concurrency fixture now
  calls `connections.close_all()` in each worker's `finally` block.
- The disjoint reservation assertion now includes the exception cause and
  balance values in its failure message to make future concurrency failures
  diagnosable.

## Imports and removals summary

Imports added:

- Confirmation: reservation policy and reservation services.
- Dispatch: sales and inventory reservation models/services and reservation
  status.
- Integration fixtures: current catalog status, lifecycle, and unit-of-
  measure constants.
- Integration tests: `ReservationStatus`.
- Concurrency fixture: Django's `connections` for worker cleanup.
- Inventory ledger regression test: `ReversalService`.

Removed:

- Obsolete catalog fixture arguments (`is_active`) and the obsolete UOM type,
  replaced by model-supported status and lifecycle values.
- Free-form movement reason strings, because the inventory ledger expects a
  `StockMovementReason` relation.
- `Dispatch.objects.active()` in the return lookup, because delivered
  dispatches are terminal but valid return references.
- The original movement reason from reversal requests, because a reason for
  one movement type cannot be attached to its inverse movement type.

## Validation

- `pytest apps/sales/tests/integration/ -v` — 12 passed.
- `pytest apps/sales/tests/concurrency/ -v` — 7 passed.
- Combined sales and inventory ledger run — 438 passed (432 sales tests and
  6 inventory ledger tests).
- Final focused confirmation, dispatch-reservation, and reversal regressions
  — 3 passed.
- `git diff --check` — passed.

The test output includes existing `pythonjsonlogger` deprecation and missing
`staticfiles/` directory warnings; neither caused a test failure.
