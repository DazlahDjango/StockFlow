# Sales isolation test troubleshooting

This note records the failures found while running
`pytest apps/sales/tests/isolation/ -v` and the fixes made before the final
passing run. The suite collected 52 tests; the first complete run had 20
failures, many caused by shared API, queryset, and tenant-boundary contracts.

## Background tasks and tenant lifecycle

The inactive-tenant test attempted `Tenant.objects.update(is_active=False)`.
`is_active` is a Python property derived from `status`, not a database field,
so Django raised `FieldDoesNotExist`. The test now sets the tenant status to
`suspended` and invokes the reservation-expiry task, rather than calling the
lower-level expiry service directly.

The task and order lifecycle task querysets also filtered on
`is_active=True`, which would fail for the same reason. They now select active,
non-deleted tenants through `Tenant.objects.active().filter(is_deleted=False)`
and apply an optional tenant ID to that queryset. Consequently, an explicit
task invocation cannot process a suspended tenant.

## Tenant-scoped API dispatch and actor access

The URL configuration mounts sales endpoints under
`/api/t/<tenant_slug>/sales/`. Django passes `tenant_slug` to the DRF view,
but detail handlers generally accept only `pk`; that mismatch caused
`TypeError` before URL-manipulation and ignored-header requests could be
handled. A shared `SalesBaseViewSet` now removes the routing-only kwarg before
dispatching to the view action, and sales viewsets inherit from it.

Sales actor resolution cached the actor under the internal key `sales.actor`,
while sales viewsets and serializers read `request.sales_actor`. Permissions
could resolve the actor, but later handlers then received `None`. The resolver
now sets both the internal cache and the public request attribute used by
sales views.

With these fixes, valid requests remain bound to the tenant from the URL and
JWT. A token issued for a different tenant is rejected by tenant-aware JWT
authentication. That response is HTTP 401, so the wrong-tenant-slug test now
accepts 401 as well as 403 or 404; each response rejects access without
disclosing the other tenant's resource.

## Tenant authorization and scoped querysets

Cross-tenant write operations correctly denied access, but raised the accounts
app's generic `PermissionDeniedError` instead of the sales domain's
`SalesPermissionDenied` expected by sales services and tests.
`SalesAssertions` now translates tenant-boundary denials to the sales
exception while preserving the original cause. Tenant comparisons and
isolation checks remain unchanged.

Two selectors called `newest_first()` for dispatches and fulfilments, but that
method was missing from their shared queryset base. It is now defined on
`SalesQuerySet` as descending `created_at` ordering, making it available to
both querysets and other sales querysets using the common base.

The soft-delete test used `SalesOrder.all_objects.for_tenant(...)`, but the
inherited generic `AllObjectsManager` did not provide the sales tenant-scoped
queryset. `SalesOrder` now uses an all-objects manager based on
`SalesOrderQuerySet`, retaining deleted-row visibility while supporting
tenant scoping.

## Customer detail query

Customer detail selection prefetched an `addresses` relation that does not
exist on the `Customer` model. Evaluating the queryset raised an `AttributeError`
for a valid same-tenant read. The invalid address prefetch was removed; valid
contact prefetching and tenant scoping remain in place.

## Isolation test adjustments

The ignored-tenant-header test referenced `tenant_a` without requesting that
fixture. The fixture is now included in the test parameters so the response's
tenant ID can be compared with the URL tenant.

The task test and wrong-tenant-slug expectation were also aligned with the
actual contracts described above. The repository `.gitignore` excludes
`tests/`, so the test-only updates are local workspace changes and do not
appear in normal Git status:

- `apps/sales/tests/isolation/test_background_task_isolation.py`
- `apps/sales/tests/isolation/test_ignored_tenant_headers.py`
- `apps/sales/tests/isolation/test_url_manipulation.py`

## Validation

- `pytest apps/sales/tests/isolation/ -q --tb=short` — all 52 tests passed.
- `pytest apps/sales/tests/services/ -q --tb=short` — passed.
- `python manage.py check` — no issues.
- `python manage.py makemigrations --check --dry-run` — no changes detected.
- `git diff --check -- apps/sales` — passed.
