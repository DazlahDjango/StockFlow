# Sales API test troubleshooting

This note records the failures found while running
`pytest apps/sales/tests/api/ -v` and the fixes applied. The initial run
collected 122 tests and reported 48 failures. Many failures shared a small set
of API/model contract mismatches; some `KeyError: 'id'` failures were
downstream effects of earlier requests returning 400 responses.

## Model relations and querysets

The dispatch and fulfilment querysets prefetched a `lines` relation that
neither model defines. `SalesOrderLineQuerySet` also prefetched `fulfilments`,
but fulfilments relate to the order, not directly to an order line. Evaluating
those detail querysets raised errors before the API could serialize a
response. The invalid prefetch helpers were removed from the corresponding
`with_full_detail()` methods; valid order, fulfilment, reservation, and return
relations remain available through their actual model relationships.

Sales policy endpoints called the inherited `active()` queryset method. That
method filters on `is_deleted`, but `SalesPolicy` is not soft-deletable and
has no such field. The tenant-scoped list, retrieve, and update queries now
avoid that invalid filter. Policy enablement continues to be represented by
the model's `is_enabled` field and its `enabled()` queryset method.

## Identifier types and entity lookup

The API serializers declared UUID fields for several related records whose
models use integer primary keys. This rejected valid IDs or passed malformed
values to ORM lookups, causing 400 responses and follow-on test failures.
Serializer fields for sales records and catalog products were aligned with
their model primary-key types. User IDs remain UUIDs where the related field
references an account user.

Availability tests used random UUIDs for products even though catalog product
IDs are integers. The tests now use a real tenant-scoped product fixture for
product, bulk, and check requests, so they exercise the successful endpoint
path rather than an invalid ID.

Customer detail lookup previously reused a queryset filtered to active
customers. That made blacklisted or suspended customers appear missing to
actions that need to retrieve them, including unblacklist. Detail lookup now
filters by tenant and soft-delete state without excluding non-active customer
statuses. Sales order lookup also converts incoming IDs using the model
primary-key field and returns the normal not-found result for invalid IDs,
instead of leaking a conversion error.

## Service caller and soft-delete contracts

Order confirmation called `check_line_availability()`, which does not exist on
`AvailabilityChecker`; its supported method is `check_line()`. The service
caller now uses that method.

The sales order confirmation action accepted `skip_availability` in the
request body but did not forward it to `OrderConfirmationService`. As a
result, an API test intended to skip inventory checks received a conflict.
The action now passes the flag through to the service.

Deleting a sales note and removing an order line passed `actor.user_id` to
`soft_delete(by=...)`, which expects a `User` instance for the `deleted_by`
foreign key. Both call sites now pass `actor.user`.

## API fixtures and permission checks

The customer-contact list test seeded its record by calling the service with
`actor=None`, even though contact creation requires an authenticated sales
actor. It now uses the actor fixture.

Return approval tests used a return-order fixture with no return lines, while
the approval service correctly rejects returns that contain no active lines.
The API fixture now adds a tenant-matched return line linked to the order.

The scoped-permission test helper mocked actor resolution but did not attach
the actor to `request.sales_actor`, which is what sales view handlers read.
The helper now attaches the selected actor as well as returning it from the
resolver, so the request exercises the intended view-only permission path.

## Throttling

The sales throttles extended DRF's `ScopedRateThrottle`, which expects each
view to define `throttle_scope`. Sales views instead select throttle classes
directly, so the scope was unset and requests were never limited. A shared
sales throttle base now applies the class's declared scope and reads the
current rate from DRF settings. The order export action now uses
`SalesExportThrottle`, matching the configured export rate rather than the
sensitive-action rate.

## Validation

- `pytest apps/sales/tests/api/ -q --tb=short` — all 122 tests passed.
- `pytest apps/sales/tests/services/ apps/sales/tests/isolation/ -q --tb=short`
  — both suites passed after the API changes.
- `git diff --check -- apps/sales` — passed.

The test runs still report an existing `pythonjsonlogger` deprecation warning
and a warning that the configured `staticfiles/` directory is missing. Neither
caused a test failure or was changed as part of this work.
