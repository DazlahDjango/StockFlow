# Accounts Services Layer Troubleshooting

## Purpose and scope

This document records the Accounts service-test failures and the fixes made for
authentication, platform-admin authentication, MFA, JWT/session rotation, API
keys, invitations, and their related audit/API contracts. It also documents
`TenantAwareJWTAuthentication` and the existing
`apps/accounts/test_tenant_login.py` integration tests.

The original pasted service-test run reported **24 failures and 75 passes**.
The failures were concentrated in API-key querysets, authentication and JWT
flows, and invitations. The corrected service suite and tenant/platform login
integration tests subsequently passed together.

Earlier Accounts smoke-test and queryset-unit-test work is covered separately
in [test_smoke_troubleshoot.md](./test_smoke_troubleshoot.md) and
[querysets_unit_troubleshoot.md](./querysets_unit_troubleshoot.md).

## Root-cause summary

| Area | Root cause | Corrective change |
|---|---|---|
| Failed login/MFA attempts | Broad atomic transactions rolled back attempt records and failure counters when the service raised an authentication exception. | Removed broad transactions around failure-producing flows; kept successful session/token writes inside explicit transactions. |
| Platform authentication | Tests did not exercise the platform-only path and some fixtures used a nonexistent membership helper. Platform MFA also needed a tenantless device scope. | Used the real tenant-membership manager in tenant tests and added platform login, MFA, and refresh coverage. Made MFA devices nullable-tenant for platform superadmins. |
| Refresh rotation | The code called SimpleJWT's blacklist API even though the blacklist app is not installed; concurrent refreshes also needed serialized updates. | Used the session's stored `refresh_jti` as the revocation/rotation record and locked the session while rotating it. |
| API-key queryset | `union()` returned a combined queryset that could not safely be further filtered by callers. | Replaced the union with an `OR` `Q` predicate and made `usable()` reuse `active()`. |
| Invitations | The service assumed fields, status values, IDs, and membership APIs that do not match the actual `TenantInvitation` model. | Resolved the API role UUID to the model's role code, used the model's statuses/managers, created membership through its manager, and preserved expiry updates across raised errors. |

## Authentication transactions: why atomic blocks moved

### The failure mode

Authentication must both reject a request and retain evidence of the rejection.
Before the fix, `AuthenticationService.login()`, `login_platform()`,
`verify_mfa()`, and `_complete_platform_mfa()` had broad
`@transaction.atomic` decorators. Their API views were also atomic. A bad
password, unknown account, invalid MFA code, missing tenant membership, or
other authentication error raised an exception after recording a
`LoginAttempt` and, for bad credentials, updating the user's failed-login
counter. The exception escaped the atomic block, so Django rolled those writes
back. The API correctly returned an error, but the security record and lockout
counter were lost.

Removing only the service decorator would not have fixed the API path: an
outer atomic block on the view would still roll back the service's writes.
Therefore the `@transaction.atomic` decorators were removed from the four
login/MFA API views as well as the corresponding broad service methods.

### What remains atomic

Transactions were narrowed to the success paths that must be all-or-nothing:

- Tenant and platform login create a session, issue and persist the token
  identifiers, update the user's successful-login state, and record the
  successful attempt inside one `with transaction.atomic()` block.
- Successful tenant and platform MFA verification consume/mark the MFA
  credential, create the session, issue tokens, update login state, and record
  success inside one atomic block.
- Invalid MFA handling occurs after that success transaction exits. It records
  the failed-login count and `INVALID_MFA` attempt, then raises the expected
  authentication error. Those writes now survive.
- `AuthenticationService.logout()` remains atomic.
- The logout and refresh API views remain atomic. Refresh needs a transaction
  for its row lock and rotation; logout groups related session changes.

This is not a general removal of transactions. It separates durable rejection
evidence from successful state transitions that must commit together.

### Invitation expiry has the same transaction issue

The invitation accept and mark-accepted methods previously used broad
decorators. When they changed an expired invitation to `EXPIRED` and then
raised `InvitationExpiredError`, the state change rolled back. The service now
uses a local atomic block to lock and update the invitation, exits that block,
and only then raises the expiry error. `InvitationAcceptView` no longer wraps
the whole request in another atomic block, which would otherwise roll back the
service's committed expiry update.

Successful membership creation and the transition to `ACCEPTED` remain in the
same transaction inside `mark_accepted()`. Invitation issue and revoke remain
atomic. The API audit event is emitted after the service's acceptance
transaction.

## Service and API changes

### Tenant and platform authentication

In [authentication.py](../../../apps/accounts/services/auth/authentication.py):

- Tenant login still requires a tenant, a usable account, valid credentials,
  and a membership resolved for that tenant before creating a session.
- Unknown users, bad passwords, inactive/suspended/archived/unverified/locked
  users, and missing tenant membership record the appropriate login attempt
  before raising.
- Platform login uses `is_platform_operator`, applies the same account-status
  checks, and creates a tenantless platform session. A platform token has
  `scope=platform` and no `tenant_id`.
- MFA completion validates the token's scope and tenant claim. A platform MFA
  challenge can only complete with `tenant=None` and a platform operator;
  tenant MFA requires the matching tenant and a current membership.
- MFA completion rechecks that MFA is still enabled. This prevents a stale MFA
  challenge from succeeding after MFA has been disabled.
- Platform MFA completion rechecks account status before creating a session.
- Bad MFA codes now persist both the failed-login counter and the
  `INVALID_MFA` attempt.

The successful flows continue to use the existing
[SessionService](../../../apps/accounts/services/auth/session.py); its
tenant/platform session constructors were not replaced by direct model writes.

### MFA device scope

In [mfa.py](../../../apps/accounts/services/auth/mfa.py), device lookup is
centralized in `_devices_for_user()`:

- A tenant-scoped call uses devices for that tenant and user.
- A `tenant=None` call is allowed only for a platform superadmin and selects
  platform devices (`tenant IS NULL`).
- Tenantless MFA operations by ordinary tenant users still raise
  `TenantContextMissingError`.
- Enroll, confirm, disable, verify, list, remove, and backup-code regeneration
  use the same scope selection, preventing platform operations from
  accidentally reading tenant devices.
- `disable()` captures the active device count before deactivating those rows;
  querying the now-deactivated queryset afterward would report zero.
- Backup-code regeneration is atomic so the old codes are deactivated and the
  replacement set is created together.

[MFADevice.tenant](../../../apps/accounts/models/mfa.py) is nullable and
blankable for platform devices. The schema migration is
[0004_nullable_platform_mfa_device_tenant.py](../../../apps/accounts/migrations/0004_nullable_platform_mfa_device_tenant.py).
Apply it to a development database with `python manage.py migrate`.

### JWT issue, refresh, and revocation

In [jwt.py](../../../apps/accounts/services/auth/jwt.py):

- `_pair()` writes the new access-token `jti` to `Session.token_jti` and the
  new refresh-token `jti` to `Session.refresh_jti`.
- Tenant refresh requires tenant context, an active tenant session matching the
  old refresh `jti`, an authenticatable user, and a current tenant membership.
- Platform refresh selects a platform-scoped session and requires an active
  platform superadmin. It does not need tenant context.
- Both refresh paths lock the matching session row with `select_for_update()`
  inside an atomic transaction. The replacement token pair updates the stored
  `refresh_jti`; replaying the old refresh token then fails.
- The old `RefreshToken.blacklist()` call was removed because the project's
  SimpleJWT blacklist app is not installed. The session's `refresh_jti` is the
  implemented source of truth for refresh-token validity.
- `blacklist_refresh()` now locates the matching session and clears its
  `refresh_jti`. It returns `False` for malformed, unknown, or already
  invalidated tokens and `True` when it invalidates a current refresh token.
- `revoke_all_user_sessions()` locks the matching active sessions, revokes
  them, and returns the number of rows actually processed.

`Session.token_jti` is the access-token check used by
`TenantAwareJWTAuthentication`; `Session.refresh_jti` is the refresh-token
rotation/revocation check.

### API-key queryset

[api_key.py](../../../apps/accounts/querysets/api_key.py) previously used a
queryset `union()` to combine non-expiring and unexpired keys. A union is not a
normal filterable queryset, so downstream chaining such as `.alive()` could
fail. `active()` now keeps one queryset and expresses the expiry condition as
`expires_at IS NULL OR expires_at > now`. `usable()` delegates to `active()`,
so both methods share the same active, non-deleted, non-expired rule.

The API-key service test file was not changed for this fix; its normal
create/authenticate/revoke/expiry paths exercise the queryset through the
service.

### Invitation model and API alignment

The service now matches the actual
[TenantInvitation model](../../../apps/tenants/models/invitation.py):

- The invitation stores a role **code** (`role`), not an Accounts `role_id`
  foreign key. `issue()` resolves the optional API role UUID to an active,
  non-deleted tenant `Role`, then stores its code. If no role UUID is supplied,
  it selects an active default role; if there is no suitable role, it raises
  `RoleNotFoundError`.
- `role_id_for()` resolves the stored code back to the corresponding active
  tenant role UUID for API output and audit snapshots.
- Invitation state uses `tenants.constants.InvitationStatus`, not the
  unrelated Accounts verification status.
- Token lookup uses the invitation manager's `for_token_hash()` method and is
  tenant-scoped and row-locked.
- Acceptance creates an active membership through
  `TenantMembership.objects.create_membership()`, then updates invitation
  status, accepted user, accepted time, and updater in the same transaction.
- Revoke parses the model's actual integer primary key and maps malformed or
  missing IDs to `InvitationNotFoundError`; repeated accept/revoke operations
  use their specific domain errors.
- The route now uses `<int:invitation_id>`. The serializer accepts an integer
  revoke ID, emits invitation IDs as strings for API consistency, and exposes
  the selected role UUID through a method field.
- Audit snapshots also derive `role_id` from the stored role code instead of
  reading a nonexistent `role_id` model field.

The API-level adjustments are in
[invitation.py serializer](../../../apps/accounts/api/serializers/invitation.py),
[invitation.py view](../../../apps/accounts/api/views/invitation.py), and
[urls.py](../../../apps/accounts/api/urls.py). The expired-invitation state is
now saved even though the service returns an expiry error.

### Audit service

[account_audit.py](../../../apps/accounts/services/audit/account_audit.py)
still records the same invitation audit events. Its invitation snapshot now
uses `InvitationService.role_id_for()` to report the API role UUID from the
tenant invitation's stored role code. This keeps audit payloads consistent
with the corrected model contract rather than attempting to access a missing
field.

## Why the service tests changed

The test changes correct invalid fixtures and assert the behavior that the
production fixes are intended to preserve. They do not replace service logic.

| Test module | Test adjustment and reason |
|---|---|
| [test_authentication_service.py](../../../apps/accounts/tests/services/test_authentication_service.py) | Replaced a nonexistent tenant-membership helper with `TenantMembership.objects.create_membership()` using valid role/status values. Removed a dead conditional placeholder in the successful-login fixture. Added assertions that unknown-user, bad-password, and invalid-MFA records persist; added platform login, tenant-user rejection, platform MFA success, and invalid platform MFA coverage. |
| [test_jwt_service.py](../../../apps/accounts/tests/services/test_jwt_service.py) | Creates real active tenant memberships before tenant refresh; decodes tokens and checks their actual `jti` claims against session state; reloads sessions before state assertions; covers old-token replay, session revocation, `blacklist_refresh()`, and tenantless platform refresh/rotation. These checks cover the session-backed design rather than assuming a blacklist app is installed. |
| [test_mfa_service.py](../../../apps/accounts/tests/services/test_mfa_service.py) | Adds the boundary test that ordinary users cannot enroll an MFA device with `tenant=None`; existing tenant TOTP, backup-code, disable, and regeneration tests continue to exercise tenant scope. Platform MFA enrollment/completion is covered by authentication-service tests. |
| [test_invitation_service.py](../../../apps/accounts/tests/services/test_invitation_service.py) | Creates a valid tenant role for invitation issuance; asserts role-code storage and role-UUID serialization; accepts the invitation and verifies active membership; checks that expiry is persisted despite the raised error; exercises model-compatible IDs and status transitions. |
| [test_api_key_service.py](../../../apps/accounts/tests/services/test_api_key_service.py) | No test rewrite was needed. Existing service-level tests cover active key creation/authentication, expiry, revocation, and invalid keys; they now execute against a chainable active-key queryset. |
| [test_account_audit_service.py](../../../apps/accounts/tests/services/test_account_audit_service.py) | Existing audit-service checks remain regression coverage. Invitation audit snapshots now derive role IDs from the corrected invitation representation. |

Other service tests in the same directory were run as regression coverage; they
were not changed to accommodate these fixes.

## Platform/superadmin authentication flow

The public platform endpoints are mounted without a tenant slug in
[config/urls.py](../../../config/urls.py) and
[apps/accounts/api/urls.py](../../../apps/accounts/api/urls.py):

| Purpose | Endpoint |
|---|---|
| Platform login | `POST /api/auth/login/` |
| Platform MFA verification | `POST /api/auth/mfa/verify/` |
| Platform refresh | `POST /api/auth/refresh/` |
| Platform logout | `POST /api/auth/logout/` |

The login and MFA verification views call `AuthenticationService` with
`tenant=None`. Successful login creates a platform session and a token pair
with `scope=platform`, without `tenant_id`. If platform MFA is enabled, login
returns a short-lived MFA-purpose token first; MFA verification then creates
the platform session and token pair.

The relevant user predicates are defined on
[User](../../../apps/accounts/models/user.py):

- `is_platform_operator` requires `is_superuser`, `is_staff`, and
  `user_type=PLATFORM`.
- `is_platform_superadmin` additionally requires `can_authenticate`.
- Login checks platform-operator identity and account status. JWT
  authentication and platform refresh require platform-superadmin status.

Platform logout is protected by the platform-superadmin check and revokes
either the current session or all platform sessions. Platform refresh is
tenantless and rotates the stored refresh `jti`.

**MFA enrollment boundary:** the MFA service now supports platform devices
with `tenant=None`, and its service tests enroll/confirm platform MFA. The
currently declared HTTP MFA enroll/confirm/disable routes are tenant-scoped;
the public platform routes expose MFA verification but not platform MFA
enrollment. A platform admin therefore needs a separately provided enrollment
path before enabling MFA through HTTP. No platform MFA enrollment endpoint was
added in this work.

## `TenantAwareJWTAuthentication`

[TenantAwareJWTAuthentication](../../../apps/accounts/authentication.py) is
the project's default DRF authentication class, configured in
[drf.py](../../../config/settings/components/drf.py). It was documented here
but **was not modified** in the service fixes.

### Request processing

1. It reads a Bearer token and validates it using SimpleJWT.
2. A token with `purpose=mfa` is marked `mfa_pending` on the request and is not
   treated as a normal authenticated access token.
3. For an access token, it loads the user and rejects users whose
   `can_authenticate` property is false.
4. It dispatches according to the token's `scope`:
   - **Platform:** requires a platform superadmin and a valid active
     tenantless session.
   - **Tenant:** requires a resolved `request.tenant`, requires the token's
     `tenant_id` to match that tenant, rejects a platform superadmin using a
     tenant-scoped token, and loads a session scoped to that tenant.
5. `_load_session()` verifies the session is active, belongs to the token user,
   and has `token_jti` equal to the access token's `jti`.
6. Platform access attaches a platform `AccessContext`/actor. Tenant access
   calls `bind_tenant_user()`, which attaches the resolved tenant membership,
   access context, actor, and session details to the request.

`TenantContextMiddleware` runs before `AccountAuthenticationMiddleware`, so a
tenant route can supply `request.tenant` before authentication is attempted.
The account middleware also invokes `TenantAwareJWTAuthentication` for Bearer
headers and records client IP/user-agent context. The same class is configured
as DRF's default authentication class. Public login views explicitly disable
DRF authentication because they establish a session rather than consume one.

### Important distinction: login/refresh membership checks

The authentication class checks the tenant claim and tenant-scoped session,
then binds the membership to the request. The service separately requires a
membership when creating a tenant login, completing tenant MFA, and refreshing
tenant tokens. The class's `bind_tenant_user()` path does not itself raise
solely because membership resolution returns `None`; tenant endpoint
permissions must enforce membership where required. Therefore these changes
prove that a removed membership cannot complete MFA or refresh into a new
session, but do not claim that every already-issued access token is
immediately invalidated at the moment membership is removed.

## `apps/accounts/test_tenant_login.py`

This existing integration-test file was included in the combined validation;
it was not modified for the service fixes. It covers the service/API boundary:

1. A user without membership is rejected before a tenant session is created.
2. An active tenant member receives tenant-scoped tokens and a tenant session.
3. Posting to `/api/t/<tenant-slug>/accounts/auth/login/` resolves the tenant
   and returns a token containing that tenant ID.
4. Posting to `/api/auth/login/` as a platform superadmin returns a
   tenantless platform token.
5. Tenant membership is rechecked when completing MFA; soft-deleting the
   membership prevents verification/session creation.
6. Refresh is rejected after the user's active tenant membership is removed.

These complement unit-level service tests: mocked authentication isolates the
membership/session rules, while the endpoint tests exercise routing, tenant
resolution, serializers, and returned token claims.

## Validation and operational notes

The final validation recorded for this work was:

```powershell
pytest apps\accounts\tests\services apps\accounts\test_tenant_login.py -v --reuse-db
python manage.py check
python manage.py makemigrations --check --dry-run
git diff --check
```

Results:

- **114 passed**, with one existing `pythonjsonlogger` deprecation warning.
- Django system checks passed.
- No model changes were missing migrations.
- `git diff --check` passed; Git printed line-ending normalization warnings for
  existing CRLF files, not whitespace errors.

The test command covers the Accounts service-test directory plus
`test_tenant_login.py`; it is not a claim that the entire Accounts test tree or
the complete project test suite was run. Apply the new nullable-MFA-device
migration to the development database with `python manage.py migrate` before
using platform-scoped MFA there.

## Follow-up: task, route, and concurrency test failures

A later run of the Accounts task, integration, isolation, and concurrency tests
reported 14 failures. The follow-up fixes were:

- API-key cleanup and MFA-health tasks are tenant-scoped. Their tests now pass
  the tenant ID instead of invoking them with `tenant_id=None`; the tasks then
  operate on the expected tenant rows.
- Email tasks import `send_email` into their own modules. The tests now mock
  the symbol where each task uses it, instead of patching the source module
  after import. Invitation tests create a valid default tenant role before
  relying on the service's default-role selection.
- `PasswordService.request_reset()` now returns the created reset's ID. The
  password-reset view passes that exact ID to the email task rather than
  querying for the newest pending reset, which could select another request
  during concurrent password-reset requests.
- `APIKeyService.create_key()` locks the user row before counting active keys
  and creating a new one. `User.record_failed_login()` likewise locks and
  reloads the user before incrementing the failed-login count, preventing
  concurrent attempts from overwriting one another.
- `AccountError` is a project exception, not a DRF `APIException` or common
  `DomainError`. The common API exception handler now converts it to the
  project's normal error envelope using its status, code, message, and
  details; invalid password-reset tokens therefore return the intended 400
  response instead of escaping as a server error.
- Tenant routes pass `tenant_slug` to view methods. `MeView.get()`,
  `PasswordChangeView.post()`, and `AdminPasswordResetView.post()` now accept
  route keyword arguments so Django REST Framework can dispatch those routes.
- Integration/isolation fixtures now create real active memberships for the
  specific tenant under test and use valid membership roles/statuses. A
  platform superadmin is intentionally permitted to access tenant context by
  the current middleware and permission policy; the isolation test now checks
  that behavior, while tenant-token cross-tenant rejection remains covered.
- Test-only login and password-reset throttles are bypassed in tests whose
  purpose is token, membership, or anti-enumeration behavior. This prevents
  shared cache counters from making unrelated tests return 429.

The final combined regression command covered the task, integration,
isolation, concurrency, password service/API, authentication service, lockout,
and API-key service tests:

```powershell
pytest apps\accounts\tests\tasks apps\accounts\tests\integration apps\accounts\tests\isolation apps\accounts\tests\concurrency apps\accounts\tests\services\test_password_service.py apps\accounts\tests\services\test_authentication_service.py apps\accounts\tests\services\test_lockout_service.py apps\accounts\tests\services\test_api_key_service.py apps\accounts\tests\api\test_password_views.py -v --reuse-db
```

Result: **96 passed**, with the same existing `pythonjsonlogger` deprecation
warning. This is still a selected Accounts regression set, not the full
Accounts or project-wide test suite.

## Follow-up: Accounts API tests

The API tests initially failed for several independent reasons:

- API throttles were using the development Redis cache. Cached counters could
  survive between test cases and runs, causing setup logins and unrelated
  endpoint tests to receive 429 responses. The API test fixtures now override
  the cache with a unique per-test LocMem cache. Throttling still applies
  within a test, but test runs no longer use or clear the development Redis
  cache.
- Tenant URL patterns pass `tenant_slug` into view handlers. Several custom
  APIView and ViewSet actions did not accept route keyword arguments, which
  resulted in `TypeError` 500 responses. Tenant-scoped handlers now accept the
  extra route arguments while retaining their existing `pk`, `user_id`, and
  `invitation_id` behavior.
- `HasPermission` checked only the actor's directly assigned permission codes,
  while `PermissionService.resolve_effective_permissions()` already grants
  account permissions to tenant owners and administrators. It now uses that
  shared effective-permissions policy, allowing tenant admins to pass the
  invitation permission check consistently with the existing access policy.
- API test memberships now specify active status and `is_active`; invitation
  tests create the default tenant role required by `InvitationService`.
  Invalid invitation tokens return the service's 404 not-found response.
- A non-existent tenant is rejected by `TenantContextMiddleware` with 403 and
  code `tenant_not_found`; the test now asserts that intentional behavior.
- Duplicate registration checks now reach `UserRegistrationService`, which
  returns the existing `EmailAlreadyExistsError` conflict response (409),
  rather than being converted to a generic serializer validation response
  (400).

Validation:

```powershell
pytest apps\accounts\tests\api -v --reuse-db --tb=short
python manage.py check
git diff --check
```

The API suite passed **69 tests**, with one existing `pythonjsonlogger`
deprecation warning. Django system checks passed. `git diff --check` passed;
Git printed CRLF-to-LF normalization warnings for existing working-copy files.
The full Accounts test tree was then run:

```powershell
pytest apps\accounts\tests -v --reuse-db --tb=short
```

Result: **263 passed**, with the same existing deprecation warning. This covers
the Accounts API, integration, isolation, service, task, concurrency, smoke,
and unit tests.
