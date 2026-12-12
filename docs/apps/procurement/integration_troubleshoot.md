# Procurement integration and tenant-isolation troubleshooting

This document records the integration and isolation failures from the
procurement test runs, their causes, and the fixes applied. It follows the
tenant-boundary behavior exercised by
`apps/tenants/tests/test_integration/test_cross_tenant_isolation.py`: a request
or service call outside the actor's tenant is denied, and no business data is
changed.

## Procurement-to-inventory receipt flow

The receiving workflow creates a goods receipt against an approved purchase
order. Posting a receipt updates its order-line received quantities and then
posts inventory movements through the inventory ledger.

### Inventory integration mock no longer matched the adapter

The end-to-end isolation test monkeypatched `_resolve_inventory_service`, but
the current adapter resolves `_resolve_ledger_service` and calls
`LedgerService.post(MovementRequest(...))`. The old patch was never used, so
the test did not observe the movements produced for each tenant.

The test now supplies a fake ledger service and movement-request class through
`_resolve_ledger_service`. It checks that both requests carry the expected
tenant and receipt identifiers. This verifies the actual adapter boundary
without relying on inventory database side effects.

### Missing inventory integration must fail visibly

The adapter previously returned an empty list when the inventory service could
not be imported. That allowed a receipt to look successfully posted without a
corresponding stock movement.

The adapter now raises `ProcurementIntegrationError` if the ledger service,
movement types, or reference types are unavailable. The missing-service test
asserts that failure explicitly. This keeps the receipt transaction from
silently succeeding when stock posting cannot happen.

## Tenant isolation failures

### Cross-tenant receipt lines could be processed

A receipt line can reference a purchase-order line using a foreign key, but
the database does not guarantee both records have the same tenant. Posting
previously trusted that relationship and began updating order-line quantities
before validating each receipt line's tenant and ownership.

Receipt posting now validates all draft receipt lines before making changes:

- Each line belongs to the receipt and the actor's tenant.
- Each referenced purchase-order line belongs to the receipt's order and the
  actor's tenant.

The service remains atomic. The regression test moves a line to another tenant,
expects a permission-denied error, and confirms the receipt and received
quantity remain unchanged.

### Approval lookup was not tenant-scoped

The pending approval lookup searched by target type and ID only. A matching
approval from another tenant could therefore be reused. The lookup now applies
`for_tenant(tenant)` before matching the target and pending status. The
approval-isolation test verifies separate tenant-scoped records for a repeated
target identifier.

### Cross-tenant list calls are denied, not returned as empty lists

Procurement query services assert that the actor belongs to the requested
tenant. Supplying another tenant therefore raises a permission-denied error;
it is not a request for a valid but empty list. The tests now follow the
tenant-isolation contract and expect the denial rather than checking for an
empty queryset.

Depending on the layer enforcing the boundary, the raised exception may be
`apps.accounts.exceptions.PermissionDeniedError` or the procurement
`ProcurementPermissionDenied`. Isolation tests accept the domain-appropriate
denial types rather than requiring only one implementation layer.

### Missing tenant context and soft-deleted records

`TenantScopedQuerySet.for_tenant(None)` deliberately raises
`TenantContextMissing`; it does not return an empty queryset. Tests now assert
this fail-closed behavior.

Procurement's custom manager had also overridden the soft-delete model's
default manager without filtering `is_deleted=False`. The procurement manager
now excludes deleted records by default. `all_objects` remains available for
operations that explicitly need deleted rows. The regression tests verify
that deleted records are hidden from `objects`, accessible through
`all_objects`, and absent from tenant-scoped active results.

## Test commands

Run the integration tests:

```powershell
py -m pytest apps\procurement\tests\test_integration\ -v
```

Run tenant-isolation and receipt-posting regressions:

```powershell
py -m pytest apps\procurement\tests\test_isolation\ apps\procurement\tests\test_integration\test_inventory_posting.py -q
```

The latest focused run of the second command passed **49 tests**. The full
procurement test suite was not run in that verification pass.
