1. Middleware — WarehouseContextMiddleware
3.1 What it does
Resolves request.warehouse and request.warehouse_scope for every incoming request that targets a warehouse-scoped endpoint. This is the mechanism that enables:

request.warehouse — used by WarehouseScopedPermission and IsAssignedToTargetWarehouse to check object-level access.

request.warehouse_scope — the frozenset of warehouse IDs the actor is assigned to. Used by WarehouseScopedPermission to gate subordinate resources.

3.2 How it resolves warehouse
Precedence (highest to lowest):

X-Warehouse header — request.META["HTTP_X_WAREHOUSE"]. Allows cross-warehouse operations (e.g. a global search across warehouses the user is assigned to).

?warehouse= query parameter — request.GET["warehouse"]. Alternative to header for URL-shareable links.

URL kwarg — resolver_match.kwargs["warehouse_id"] or resolver_match.kwargs["warehouse_slug"]. This is the canonical path for nested routes like /warehouses/<warehouse_id>/locations/.

Reference resolution order per candidate: pk (UUID) → slug → code. So ?warehouse=WH-0001 works, as does ?warehouse=main-warehouse, as does ?warehouse=<uuid>.

3.3 What it does NOT do
Does NOT resolve tenant. Tenant resolution stays in tenants.middleware.TenantContextMiddleware. This middleware reads request.tenant and returns early if it's None.

Does NOT trust client-supplied tenant. If a request includes tenant_id in the body or as a header, it's ignored. The warehouse is always resolved against request.tenant.

Does NOT authenticate or enforce tenant membership. `TenantContextMiddleware` resolves the tenant first, `AccountAuthenticationMiddleware` authenticates bearer tokens and API keys once tenant context is available, and `TenantAccessMiddleware` enforces tenant membership. DRF also validates its configured authentication class. This middleware runs after those middleware and Django's `AuthenticationMiddleware`.

Does NOT raise on missing warehouse context. If no warehouse reference is present, request.warehouse stays None and request.warehouse_scope stays empty. Subordinate views (LocationViewSet, etc.) declare WarehouseScopedPermission which handles request.warehouse is None by deferring to the URL kwarg resolution in the view itself.

3.4 Exempt paths
python
EXEMPT_PATH_PREFIXES = (
    "/api/auth/",
    "/api/tenants/",
    "/api/schema/",
    "/api/docs/",
    "/health/",
    "/admin/",
)
Paths matching these prefixes skip middleware processing entirely — request.warehouse and request.warehouse_scope remain None/empty.

/api/t/<slug>/warehouse/ is NOT exempt. Every warehouse URL goes through resolution. This is intentional — warehouse context is required for all subordinate resource views.

3.5 Scope enforcement
After resolving request.warehouse:

If request.user is authenticated, load warehouse_scope = AssignmentScopeService.warehouse_ids_for_user(tenant, user).

If warehouse_scope is non-empty AND the resolved warehouse is not in the scope, raise WarehouseScopeDenied immediately — before any view code runs.

If warehouse_scope is empty (platform admin / tenant admin), no scope check is performed. This matches the permission layer's behavior — the permission checks empty scope as "no restriction". Two independent gates must agree, or a gap opens.

Why empty scope allows? A platform admin or tenant owner typically has zero warehouse assignments (they don't "work in a warehouse" — they administer the tenant). Denying them any warehouse access would be wrong. The policy layer still gates what they can do — an admin with warehouse.location.view but no assignments can view all warehouse locations, but a fresh admin without that policy sees nothing. Two gates: scope (which warehouses?) and policy (what may you do?). Empty scope means "no warehouse restriction" — policy alone governs.

3.6 Why fail-closed on scope denial
WarehouseScopeDenied is raised inside the middleware — before the view, before the serializer, before any ORM access. This means a scoped-down user physically cannot reach code that would query data outside their scope. Defense in depth: even if a view forgot to declare WarehouseScopedPermission, the middleware prevents cross-scope access at the HTTP boundary.

The only way to bypass middleware scope is to declare the route as exempt — which is a deliberate, greppable, and testable change (add a prefix, add a test in tests/middleware/test_warehouse_context.py).

3.7 Interaction with DRF authentication
Middleware runs before DRF authentication. request.user at middleware time is AnonymousUser. This means scope resolution in the middleware only happens after authentication, i.e. it will always see AnonymousUser during the middleware pass.

Two valid approaches:

(a) Middleware-populated scope, permission-enforced — the middleware populates request.warehouse_scope = frozenset() (empty) for unauthenticated requests. DRF authentication then runs, populates request.user, and the permission (WarehouseScopedPermission) re-resolves scope from AssignmentScopeService using the now-authenticated user. This is what the current implementation does implicitly — the permission layer re-resolves scope per-request rather than trusting request.warehouse_scope from middleware.

(b) Middleware-populated scope trusted downstream — middleware resolves scope in a process_view hook (after authentication). DRF doesn't support this natively; you'd need a custom authentication class that populates scope during authenticate(). More invasive.

The current implementation takes (a) — the middleware's request.warehouse_scope is advisory only; the permission layer re-resolves. This is safe by construction but does one extra query per request. If this becomes a bottleneck, cache AssignmentScopeService.warehouse_ids_for_user at the actor level (per-request memoization via request.warehouse_scope populated after auth in a custom authentication class). Not necessary now.

Consequence: the middleware currently does not raise WarehouseScopeDenied on unauthenticated requests (nothing to check). After authentication, the permission layer raises WarehouseScopeDenied via the WarehouseScopedPermission chain. Same end result, one layer later. The middleware's scope-enforcement code path is reachable only if a future authentication class populates request.user before the middleware runs (i.e. if middleware is moved after DRF authentication in the stack). This is a known subtlety — keep it in mind if you refactor authentication.

3.8 Test coverage planned
tests/middleware/test_warehouse_context.py must cover:

Exempt paths skip processing.

Unauthenticated request → no warehouse resolution attempt.

Header-based resolution.

Query-param-based resolution.

URL-kwarg-based resolution.

Precedence: header > query > URL.

Reference resolution: UUID → slug → code.

Nonexistent warehouse → WarehouseNotFoundError.

Wrong-tenant warehouse → WarehouseNotFoundError (does not leak existence in other tenants).

Scoped-down user accessing an unauthorized warehouse → WarehouseScopeDenied (once the authentication ordering subtlety is exercised via a test that simulates a post-auth middleware call).

Empty scope (admin) user → no scope denial.

request.warehouse_scope is populated correctly.

. Cross-layer integration summary
4.1 What the middleware provides to the API layer
request.* Consumer Purpose
request.tenant Every view Passed to service calls
request.warehouse WarehouseScopedPermission, IsAssignedToTargetWarehouse Object-level scope check
request.warehouse_scope WarehouseScopedPermission (advisory — re-resolved in permission) Collection-level scope check
request.user require_warehouse_actor Actor resolution
4.2 What the API layer provides to the service layer
Nothing. Views pass arguments (actor, tenant, warehouse, parsed data) to services. Services do not read from request.

Exception: WarehouseAudit.record_* accepts request=request so the audit event can capture actor_ip and user_agent. This is the only place a request object is passed into the service layer, and it's purely for audit enrichment — no business logic inspects it.

4.3 What the service layer provides to the API layer
Persisted model instances, exception types, and audit events. That's all. No serializers, no dicts, no HTTP status codes.

1. Open items before tests
TenantMembership field-name verification — AssignmentViewSet._resolve_user filters on is_deleted=False; if TenantMembership uses an enum status, adjust. Verify in apps/tenants/models/membership.py.

LocationUpdateService.change_status event code — currently uses warehouse.location_updated with metadata.change="status". If a dedicated event code is preferred, add warehouse.location_status_changed to _FALLBACK_ACTIONS. Cosmetic.

SettingsView._update location-field resolution — logic currently lives in the view; a future SettingsUpdateService.update_with_locations would move it into the service layer. Not a correctness issue.

Scope caching — AssignmentScopeService runs one query per request (via WarehouseScopedPermission). If tests reveal N+1 at scale, cache per-request via a @cached_property on the actor, invalidated per-request. Deferred.
