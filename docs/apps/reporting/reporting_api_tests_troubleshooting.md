# Reporting API test troubleshooting

## Scope and result

This note records the fixes for `apps/reporting/tests/api`. The complete system test suite was not run.

Run the focused API suite with:

```powershell
.\flow\Scripts\python.exe -m pytest apps\reporting\tests\api\ -v --reuse-db --tb=short
```

Final result: **75 passed, 1 skipped**. The throttle test is skipped because `DEFAULT_THROTTLE_RATES` is not configured in the test settings.

## Root causes and fixes

### Django middleware initialization

`ReportTimingMiddleware` imported `getLogger` from `django.utils.log`, where it is not available. That prevented Django from loading the middleware stack and caused cascading failures throughout the API suite. The module now uses Python's `logging.getLogger`.

### Tenant permissions and request actor

Tenant JWT authentication built an `AccessContext` without the active tenant role's permission codes. Reporting endpoint permissions therefore denied authenticated users. Authentication now resolves active, non-deleted permissions from the membership's active role. The API fixture provisions the Reporting policy permissions and `account.view` on that role, exercising the real authorization path.

`RequestContextMiddleware` also was not registered in `MIDDLEWARE`, and its old implementation would have bound the Django user instead of the resolved `Actor`. It is now registered after tenant access middleware and binds the resolved actor and tenant for service calls.

Report execution needs the actor after DRF has authenticated the JWT. `ReportScopeMiddleware` runs earlier and may have stored `None` in `request.reporting_actor`; `ReportRunView` now resolves the actor from the authenticated DRF request before calling the executor.

### Tenant route argument

The root Reporting route includes `tenant_slug`, but the Reporting handlers don't accept it. Passing it through caused `TypeError` responses. Reporting views now inherit from `ReportingAPIView`, which removes only this routing-only kwarg and preserves endpoint-specific values such as job and saved-report IDs.

### Success response envelope

The configured `EnvelopeJSONRenderer` wraps successful API responses in `{"data": ...}`. Reporting API tests were asserting unwrapped bodies, unlike the repository's API contract. Those tests now inspect the `data` field.

The renderer also treated any payload containing a `meta` key as an already-wrapped response. Report execution uses `meta` for report metadata, so this incorrectly bypassed the standard envelope. The renderer now recognizes an existing envelope by its `data` field; the execution-with-metadata test verifies the resulting shape.

### Movement history provider result

Movement-history data providers can return a QuerySet or a regular list. The API view unconditionally called `.values()`, which raised `AttributeError` for list results. The view now selects fields when the provider supports `.values()` and otherwise passes the iterable to the serializer.

### Unknown report key status

The report-key permission used a generic permission denial for unknown keys, producing HTTP 403 while the report API contract expects a not-found response. It now raises `ReportingReportNotFound`, which the existing exception handler maps to HTTP 404.

### Cross-tenant token test

A request using a valid tenant-A token against a tenant-B route is rejected during tenant authentication with HTTP 401. The isolation assertion now accepts 401 alongside 403 and 404; it still verifies that the request is denied.

## Validation notes

- The focused API suite passes: **75 passed, 1 skipped**.
- Python compilation checks passed for the changed API modules and tests.
- `git diff --check` passed; Git emitted only line-ending normalization warnings.
- No complete project-wide test suite was run.

## Related documentation

See [reporting_services_troubleshooting.md](./reporting_services_troubleshooting.md) for Reporting service test fixes.
