# Reporting services test troubleshooting

## Scope and baseline

This note records the fixes for failures in `apps/reporting/tests/services`. The full system test suite was not run.

The reported run showed widespread failures across service areas. A focused reproduction using:

```powershell
.\flow\Scripts\python.exe -m pytest apps\reporting\tests\services -v --reuse-db --tb=short
```

reproduced 104 failures, 73 passes, 4 skips, and 3 errors. Many failures shared a small number of causes rather than independent defects.

## Root causes and fixes

### Actor and tenant request context

Services that call `current_actor()` read it from the shared request context, but the service tests only constructed an actor inside `scope`. That left dashboard, activity, report-run, and export-job service calls unauthenticated.

The service test `bind_scope_actor` fixture now binds `scope.actor` and `scope.tenant` through `request_context`. The explicit missing-actor executor test opens a nested context with `actor=None`, so the autouse fixture cannot accidentally make an unauthenticated request appear authenticated.

### Accounts report policy name

The accounts report registry used `accounts.view`, while the registered accounts policy is `account.view`. `ReportingGuard` passes the report definition’s permission to `AccountAssertions.assert_policy`, so the mismatch produced an unknown-policy error and then a reporting access denial.

The accounts user and email-verification reports now use the registered `account.view` policy. Reporting test actors include that permission so they represent an actor allowed to execute those reports.

### Snapshot foreign keys and fixture integrity

Several snapshot tests supplied hard-coded IDs such as `product_id=1`, `warehouse_id=1`, `supplier_id=1`, and `reason_id=1`. These were not guaranteed to exist in the test database, so PostgreSQL rejected the snapshot rows and produced teardown errors.

Reporting test fixtures now create real products, customers, suppliers, warehouses, and movement reasons. Snapshot provider doubles use those persisted IDs. Tests that need multiple rows use distinct related objects while keeping the rows’ tenant consistent.

The drift-report test now uses `timezone.localdate()` rather than a fixed date outside its one-day query window.

### Upsert against conditional unique constraints

Snapshot models use soft-delete-aware partial unique constraints (`is_deleted=False`). PostgreSQL cannot use those partial indexes as the unconditional conflict target required by `bulk_create(update_conflicts=True)`, which caused “no unique or exclusion constraint matching the ON CONFLICT specification.”

The snapshot services now share `services/snapshot/_upsert.py`. It performs per-row `update_or_create` operations against non-deleted rows, provides all generated fields when creating a row, and updates only the fields previously declared for conflict updates. The public service methods remain atomic. This preserves the ability to create a new live row when an older matching row has been soft-deleted.

The stock-snapshot regression test runs the upsert twice with changed quantity data and verifies both that only one row remains and that the existing row is updated.

### Audit target IDs

Audit wrapper calls for not-yet-persisted entities (including snapshot and aggregate rebuilds) passed an empty target ID. The common audit service requires target type and target ID to be supplied together.

The reporting audit wrappers now prefer the entity primary key, then an explicit `target_id` or `snapshot_date` from metadata, and finally the event code as a stable non-empty fallback. The snapshot audit test verifies the date-derived target ID.

### Iterable results and QuerySet-only operations

Provider results may be Django QuerySets, lists, or lightweight QuerySet-like test doubles. The inventory-overview test double implements `count()`, `order_by()`, and slicing, but is deliberately not iterable. Treating every non-Django-QuerySet result as a Python iterable therefore broke this test even though its fake represents the provider interface.

No extra `conftest.py` or database marker is needed for `test_inventory_overview_service.py`: its `scope` fixture depends on the tenant/user fixtures that enable the database. The failure was the fake/result protocol, not absent database access.

The KPI and inventory-overview dashboard services now distinguish QuerySets, QuerySet-like values, and ordinary iterables. QuerySets retain database-side ordering and slicing; QuerySet-like fakes use their count/order/slice interface without needing to be iterable; ordinary iterables are sorted and sliced in Python. This also avoids treating `list.count` as the zero-argument QuerySet count method. Activity-feed summary uses the same QuerySet-versus-iterable distinction and avoids consuming a non-QuerySet iterable twice.

### Provider-backed service tests

The shared service fixture intentionally replaces reporting data providers with empty fake data. Tests that create database rows but then call provider-backed `list_entries` or `list_runs` were reading the empty fake instead of the rows they created.

Those tests now explicitly override the relevant provider with a tenant-scoped queryset. This preserves the provider seam while making the test input match the expected output.

### Export job file persistence

`mark_completed` saved the generated file through the storage backend but omitted `file` from `save(update_fields=...)`. The export status and metadata persisted while the file name did not, so `download_payload` correctly reported that no file was available.

The export job model now includes `file` in the update fields. The existing completed-export service test verifies the payload metadata and non-zero file size.

### Report-run parameters and pruning test data

`record` converted an explicitly supplied empty parameter mapping to `None` through `parameters or None`. It now preserves `{}` and uses `None` only when no parameters were supplied.

The pruning test now explicitly updates `created_at` after factory creation. `auto_now_add` can override a supplied factory timestamp, which had left the supposed old row recent and outside the prune cutoff.

### Export dispatch database setup

The unknown-job export test performs a database lookup, and the no-task-ID test needs a persisted job because cancellation must inspect the stored task ID. The tests now create/use database-backed jobs instead of calling database code without setup or using an unsaved model instance.

## Validation

The initial focused core verification passed:

```powershell
.\flow\Scripts\python.exe -m pytest apps\reporting\tests\services\audit apps\reporting\tests\services\snapshot apps\reporting\tests\services\execution\test_report_executor.py apps\reporting\tests\services\export\test_export_dispatch.py -q --reuse-db --tb=short
```

Result: 63 passed.

After the inventory-overview fake compatibility fix, the user-reported service groups passed:

- Activity, audit, detail, execution, export, report-run, saved-report, and snapshot tests: **151 passed**.
- Dashboard tests excluding inventory overview: **27 passed**.
- Inventory-overview tests: **3 passed in 4.40s**.

Together these user-reported/focused runs cover 181 Reporting service tests. The complete system test suite was not run. `git diff --check` completed successfully; Git only reported working-tree line-ending normalization warnings.

## Related documentation

See [reporting_unit_tests_troubleshooting.md](./reporting_unit_tests_troubleshooting.md) for the earlier unit-test fixes.
See [reporting_api_tests_troubleshooting.md](./reporting_api_tests_troubleshooting.md) for Reporting API test fixes.
