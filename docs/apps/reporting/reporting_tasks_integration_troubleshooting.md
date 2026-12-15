# Reporting task and integration test troubleshooting

## Scope and result

The failing run covered `apps/reporting/tests/tasks/` and
`apps/reporting/tests/integration/`. The reproduced suite initially had
failures in task authorization, tenant fanout, related-record fixtures,
report permissions, and numeric assertions. After the fixes below, all
**48 tests passed**.

## Root causes and fixes

### Background jobs had no authenticated actor

Celery tasks reconstruct a report scope from a persisted tenant ID and do not
run inside a user request. `run_report`, snapshot writers, activity ingestion,
and reconciliation nevertheless required the request actor, so those jobs
failed with `ReportingPermissionDenied: Authentication required`.

These services now accept `system=False`. Trusted task entry points opt into
`system=True`; the default remains `False`, and `ReportingGuard.assert_scope`
still runs in system mode. This keeps tenant context mandatory while avoiding
interactive-user authorization for work initiated from persisted task data.
The executor regression test verifies both behaviors.

### Fanout queried a property as a database field

`Tenant.is_active` is a read-only property derived from the persisted `status`
field. Filtering a queryset by `is_active` raised `FieldError`. Both task
fanout queries now select `status=TenantStatus.ACTIVE`; the inactive-tenant
fixture suspends its tenant, and the test verifies that it is not enqueued.

### Snapshot fixtures referenced invalid or cross-tenant records

Several task fakes used hard-coded IDs such as `product_id=1` or records from a
different tenant. Those IDs are not guaranteed to exist and could violate
foreign keys or tenant isolation. The tests now create persisted products,
warehouses, and suppliers for the task tenant and use their IDs. Optional
customer, supplier, and movement-reason references are left null where the
test does not exercise that relationship.

### Integration fixtures did not match service and policy contracts

The end-to-end fixture had an actor but did not bind it into request context,
so dashboard and detail services could not resolve the current actor. The
integration fixture now binds the scope actor and tenant for the test.

Two report definitions also named policies that were not registered:
catalog product reports now use `catalog.product.view`, and MFA reports use
`account.mfa.view`. The fixture grants those permissions, along with
`account.view` for the user summary.

The sales integration test used unsupported `SalesOrder` arguments
(`reference` and `total_reserved_quantity`). It now uses the model's
`order_number` field and omits the nonexistent reserved-quantity field.

### Decimal values were asserted as integers

Dashboard stock totals are returned as decimal strings (for example,
`"100.0000"`). Integration assertions now parse those values as `Decimal`
instead of calling `int()`.

### Invalid stock-rollup tenants are not retried

An unknown or inactive tenant is a deterministic scope error, not a transient
task failure. The stock-rollup task now returns a structured error with
`rows: 0` for `ReportingTenantRequired` instead of retrying it.

## Verification

The requested task and integration suites passed:

```powershell
.\flow\Scripts\python.exe -m pytest apps\reporting\tests\tasks\ apps\reporting\tests\integration\ -v --reuse-db
```

Result: **48 passed in 20.70s**.

The executor, snapshot, and activity-ingest regressions also passed:

```powershell
.\flow\Scripts\python.exe -m pytest apps\reporting\tests\services\execution\test_report_executor.py apps\reporting\tests\services\snapshot\ apps\reporting\tests\services\activity\test_activity_ingest.py -v --reuse-db
```

Result: **39 passed in 13.33s**. The full application test suite was not run.

## Related documentation

- [Reporting isolation and concurrency test troubleshooting](./reporting_isolation_concurrency_troubleshooting.md)
- [Reporting services test troubleshooting](./reporting_services_troubleshooting.md)
- [Task execution notes](../../patched/tasks.md)
