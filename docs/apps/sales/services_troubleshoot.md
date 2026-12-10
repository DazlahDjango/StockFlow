# Sales service test troubleshooting

This note records the sales service test failures found and fixed during the run
that began with `pytest apps/sales/tests/services/ -v`. The initial output
contained many failures and setup errors; most shared a small number of
service/model contract mismatches.

## First investigation and shared failures

### Sales order sequence

Order creation failed while requesting the next order number because the
sequence path treated `SalesSequence` as a soft-deletable model and called
`all_objects`/resurrection behavior it did not have. Its manager was also
inappropriate for sequence rows. The sequence model now uses the general sales
manager, and the sequence service works with a tenant object or scalar tenant
ID without assuming soft-delete fields.

### Customer manager and audit actors

- Customer lookups used `Customer.all_objects.for_tenant(...)`, but that
  manager/queryset combination was missing. A queryset-backed `all_objects`
  manager was added.
- Sales audit helpers could receive an actor ID, while audit records require a
  `User` relation. The helper now resolves scalar IDs to users before creating
  audit events.
- Customer and contact soft-delete calls supplied an actor ID to a method that
  expects the related user object. Those calls now pass the user instance.

These failures appeared across otherwise unrelated tests because they are
shared service/model boundaries.

### Inventory posting and availability contracts

Sales dispatch and return services called `IssueService.post` and
`ReceiptService.post` with a `MovementRequest`, but those adapters did not
exist. Adapters were added to delegate to the inventory ledger's existing
`LedgerService.post` entry point. This also gave the sales test fixture a
concrete posting method to stub.

The no-product availability response omitted `backorder_permitted`, unlike
the normal response shape. That field is now returned consistently, including
when `product_id` is absent.

### Return requestability

Return-request tests exposed a missing order-state check. An
`assert_return_requestable` assertion was added so return requests are
accepted only for eligible order states.

## Failures found in the focused rerun

### Tenant ID comparisons

Two tests compared an in-memory FK's string `tenant_id` with an integer
database primary key. The stored relationship was correct; the test
comparisons now normalize both values to strings rather than changing tenant
isolation or database behavior.

### Customer status validation

Order creation queried only active customers before checking their status.
Consequently, a blacklisted or suspended customer was treated as if no
customer had been supplied, and the intended validation exceptions were never
reached. The lookup now finds the tenant's customer first, then applies the
existing blacklist and active-status checks.

### Unit-price precision

Model-produced prices such as `20.0000` were rejected because the validator
counted their representational decimal places. Validation now compares the
value with its two-decimal quantized value: trailing zeroes are accepted, but
nonzero precision beyond two decimal places is still rejected.

### Quotation and repeat-order line relations

Quotation/repeat-order services copied product, variant, unit-of-measure, and
warehouse IDs into fields that expect related model instances. This failed
when Django constructed the new `SalesOrderLine`. The line validator now
resolves catalog records through the existing tenant-scoped
`CatalogLookupIntegration`, checks that a variant belongs to the selected
product, and resolves a line warehouse before constructing the line.

## Failures found by the next full run

The first full rerun exposed issues beyond the initial six failures:

### Reservation reference type

Sales reservations used `ReferenceType.SALES_RESERVATION`, which inventory
does not define. The supported `ReferenceType.SALES_ORDER` is now used for
these inventory reservation references.

### Realistic inventory fixtures

Several local sales tests used order lines with no product. Reservation and
dispatch services correctly require products, so the sales line factory now
creates a tenant-matched product by default. The inventory-service test stub
now returns persisted stock-reservation/movement records instead of placeholder
objects, allowing the sales-side foreign keys and dispatch reversal path to be
exercised. Reservation-order tests also create stock balances so their
availability checks have inventory to reserve.

### Reservation status synchronization

Calling `reserve_line` directly updated the line and reservation but did not
update the parent order's status. The service now moves the order to
`RESERVED` when all active lines are reserved, or `PARTIALLY_RESERVED` when
some reservation has been made. This keeps individual reservation calls
consistent with order-level reservation behavior and allows releasing the
reservation to return the order to `CONFIRMED`.

### Dispatch movement tracking

Dispatch code already saved and later read `SalesOrderLine.stock_movement`,
but the model had no such field. The model now has a nullable FK to
`inventory.StockMovement`, with a new migration,
`0002_sales_order_line_stock_movement.py`. This lets dispatch persist the
posted issue movement and reverse it if a dispatch fails or is cancelled.

### Rejected approval transaction

`OrderApprovalService.reject` updated the order and then raised
`OrderApprovalRejected` inside a method-wide atomic transaction. The exception
rolled back the rejection and transition-to-draft updates. The method now
commits those changes in an inner atomic block, then raises the expected
domain exception after the block.

## Local test files and validation

The repository's `.gitignore` excludes `tests/`. The following sales test
factory/fixture adjustments were therefore applied in the local workspace but
do not appear in normal Git status:

- `apps/sales/tests/factories/sales_order_line.py`
- `apps/sales/tests/services/conftest.py`
- `apps/sales/tests/services/test_reservation_creation.py`
- `apps/sales/tests/services/test_order_creation.py`
- `apps/sales/tests/services/test_customer_management.py`

Final validation for this troubleshooting run:

- `pytest apps/sales/tests/services/ -q --tb=short` — passed.
- `python manage.py check` — no issues.
- `python manage.py makemigrations --check --dry-run` — no changes detected.
- `git diff --check -- apps/sales` — passed. The repository-wide check still
  reported trailing whitespace in unrelated supplier files; those files were
  not changed as part of this sales work.