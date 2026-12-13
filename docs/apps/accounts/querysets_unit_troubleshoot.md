# Accounts queryset unit-test troubleshooting

This note records the failure in
`apps/accounts/tests/unit/test_querysets.py` and the test correction.

## Failure

`TestTenantScopedQuerySet.test_tenant_alive_and_deleted` failed while chaining
`.alive()` onto `qs.for_tenant(None)`, with:

```text
FieldError: Cannot resolve keyword 'is_deleted' into field. Choices are:
```

## Cause

The test constructed the queryset with `model=None`. For a missing tenant,
`TenantScopedQuerySet.for_tenant(None)` correctly returns `self.none()` to fail
closed. Chaining `.alive()` or `.deleted()` still adds a filter on `is_deleted`.
Django needs the queryset's model metadata to resolve that field, but the
test's queryset had no model.

`TenantScopedQuerySet` inherits from `SoftDeleteQuerySet`, whose `alive()` and
`deleted()` methods filter on `is_deleted`. A tenant-scoped model such as
`Role` provides that field through `TenantScopedModel`.

## Fix

The tests now construct `UserQuerySet` with the real `User` model and
`TenantScopedQuerySet` with the real `Role` model. This gives Django valid
metadata while preserving the original fail-closed behavior being tested.
The chained test also asserts that both the alive and deleted querysets remain
empty when the tenant is missing.

No production queryset behavior needed to change; the defect was the test's
invalid `model=None` setup.

## Verification

Run the focused queryset tests:

```powershell
.\flow\Scripts\python.exe -m pytest apps\accounts\tests\unit\test_querysets.py -v --reuse-db
```

Result: **4 passed**. Pytest reported the existing `pythonjsonlogger`
deprecation warning; it did not fail the tests. This focused result does not
represent a rerun of the full Accounts unit-test directory.

## Related code

- [Queryset unit tests](../../../apps/accounts/tests/unit/test_querysets.py)
- [Accounts queryset bases](../../../apps/accounts/querysets/base.py)
- [Role model](../../../apps/accounts/models/role.py)
- [Tenant-scoped model base](../../../apps/common/models/tenant_scoped.py)
