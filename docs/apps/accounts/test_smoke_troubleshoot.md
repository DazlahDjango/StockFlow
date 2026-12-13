# Accounts smoke-test troubleshooting

This document records the failures found while running
`apps/accounts/tests/test_smoke.py`, their causes, and the fixes applied.

## Tenant user queries failed on the membership relation

The user queryset used `tenant_memberships` in its membership prefetch and
tenant filters. That reverse relation does not exist on `User`; the tenant
membership relationship is named `memberships`. The incorrect name caused the
queryset methods used by the tenant-isolation smoke test to fail.

`UserQuerySet.with_memberships()`, `for_tenant()`, and `for_tenant_id()` now use
the `memberships` relation. The tenant filters continue to include only active
memberships and return no users when the tenant argument is missing.

## Factory tests accessed the database without enabling it

The smoke tests create users, profiles, roles, permissions, sessions, MFA
devices, API keys, and tenant records. These operations require database access,
but the module did not mark all its tests for database use.

The module now sets `pytestmark = pytest.mark.django_db`, allowing the tests and
their database-backed fixtures to run with pytest-django.

## Tenant-isolation assertions did not match tenant creation behavior

The isolation test originally expected tenant-filtered user queries to exclude
the tenant owner. The `tenant` fixture calls the tenants service to create each
tenant, and tenant creation adds the owner as an active member. Therefore the
owner is correctly returned by `User.objects.for_tenant(tenant)`.

The test now asserts that each tenant's owner is returned only for that
tenant. It also checks that `for_tenant_id()` agrees with `for_tenant()`, that
`with_memberships()` prefetches the expected owner, and that tenant-scoped
roles and custom permissions are not visible across tenants.

## The profile factory attempted to create a duplicate profile

Saving a new `User` triggers `ensure_user_related_records` in the Accounts
signals, which creates a `UserProfile` for that user. `UserProfileFactory`
creates its user through `UserFactory`, so by the time the profile factory
creates its profile, the one-to-one profile row already exists. Attempting to
insert another row for the same user violates the unique constraint on
`UserProfile.user`.

The factory now reuses the service-created profile with
`UserProfileService.get_or_create()` and applies the factory's profile values
through `UserProfileService.update()`. This preserves the generated
`display_name` and other factory fields without creating a second profile.

## Test command and result

Run the smoke tests with the project's virtual environment:

```powershell
.\flow\Scripts\python.exe -m pytest apps\accounts\tests\test_smoke.py -v --reuse-db
```

Result: **11 passed**. Pytest reported one `pythonjsonlogger` deprecation
warning; it did not fail the tests and is unrelated to the smoke-test fixes.

An attempted run targeting the whole `apps/accounts/tests` directory reported
only the 11 smoke tests. That result does not establish that the wider Accounts
test suite was collected or passed; treat the result above as smoke-test
coverage only.

## Related code

- [User queryset](../../../apps/accounts/querysets/user.py)
- [Smoke tests](../../../apps/accounts/tests/test_smoke.py)
- [Profile factory](../../../apps/accounts/tests/factories/profile.py)
- [User signal handlers](../../../apps/accounts/signals.py)
- [Profile service](../../../apps/accounts/services/profile/profile_manager.py)
- [Accounts test fixtures](../../../apps/accounts/tests/conftest.py)
