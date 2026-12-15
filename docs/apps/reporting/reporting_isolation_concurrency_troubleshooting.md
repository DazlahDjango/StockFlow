# Reporting isolation and concurrency test troubleshooting

## Scope and result

The reported run covered `apps/reporting/tests/isolation/` and
`apps/reporting/tests/concurrency/`. Reproducing it produced **19 failures,
9 errors, and 42 passes** across 70 tests.

The errors and failures came from a few shared causes: fixtures were defined
under sibling test directories, some tests used the database without enabling
it, service tests did not bind the actor from their scope into request context,
and concurrent export workers could both read a job before either updated its
status.

## Root causes and fixes

### Test fixtures were isolated to sibling directories

Pytest discovers fixtures from the current test directory and its parents; a
fixture in `tests/api/conftest.py` is not available to tests under
`tests/isolation/`. As a result, isolation tests could not find
`tenant_client`, `tenant_base_url`, or `other_tenant_base_url`. The concurrency
tests similarly could not use `override_provider`, which was defined only in
the services and API directories.

The isolation directory now provides its own authenticated tenant client and
tenant URL fixtures, reusing the root `api_client_for` fixture. The concurrency
directory has a local `override_provider` fixture for replacing data-provider
functions during race tests.

### Service calls had no current actor

The isolation tests construct a `scope` containing an actor, but service
methods such as activity unread-count and export get/list/cancel read the actor
from the shared request context. Without binding that context,
`ReportingGuard` raised `ReportingPermissionDenied: Authentication required.`

An autouse fixture in the isolation conftest now binds the scope's actor and
tenant for tests that request `scope`. The services remain responsible for
their normal authorization checks.

### Database access was not enabled in several tests

Three test paths performed database work without requesting the `db` fixture:

- The missing-warehouse-field scope test creates and queries an activity entry.
- The snapshot `for_tenant(None)` parameterized cases create records through
  factories before querying them.
- The malformed-tenant-slug request reaches tenant-resolution middleware, which
  queries the tenant table. Without database access, that produced a 500 rather
  than the expected tenant-not-found response.

Those tests now request `db`, allowing the intended assertions to run.

### Concurrent export starts were not serialized

`mark_running` was atomic, but atomic blocks alone did not prevent two
transactions from reading the same pending job before either saved its new
state. The race test observed two successful transitions.

`mark_running` now loads the job with `select_for_update()` inside its existing
atomic transaction. The first caller transitions the pending job; the next
caller waits for the row lock, sees the updated state, and receives the
existing invalid-transition error.

### Snapshot race fixtures used non-guaranteed foreign-key IDs

The stock-snapshot race fake used `warehouse_id=1` and `product_id=1`.
Those IDs are not guaranteed to exist in a test database, so the upsert could
fail its foreign-key constraints after the missing fixture was addressed.

The test now uses the persisted `reporting_warehouse` and `reporting_product`
fixtures, keeping the generated snapshot's tenant and related records valid.

## Verification

The affected isolation and concurrency tests passed:

```powershell
.\flow\Scripts\python.exe -m pytest apps\reporting\tests\isolation\test_ignored_tenant_headers.py apps\reporting\tests\isolation\test_url_manipulation.py apps\reporting\tests\isolation\test_activity_feed_isolation.py apps\reporting\tests\isolation\test_export_isolation.py apps\reporting\tests\isolation\test_scope_fail_closed.py apps\reporting\tests\isolation\test_snapshot_isolation.py apps\reporting\tests\concurrency\test_export_state_transition_race.py apps\reporting\tests\concurrency\test_snapshot_upsert_race.py -q --reuse-db --tb=short
```

Result: **54 passed**.

The complete requested directories also passed:

```powershell
.\flow\Scripts\python.exe -m pytest apps\reporting\tests\isolation\ apps\reporting\tests\concurrency\ -v --reuse-db --tb=short
```

Result: **70 passed in 106.28s**. In addition, the previously racy
`test_concurrent_mark_running_only_one_succeeds` case passed **5 consecutive
runs**.

The full application/system test suite was not run.

## Related documentation

- [Reporting data-provider tests](./reporting_data_provider_tests.md)
- [Reporting services test troubleshooting](./reporting_services_troubleshooting.md)
- [Reporting API test troubleshooting](./reporting_api_tests_troubleshooting.md)
