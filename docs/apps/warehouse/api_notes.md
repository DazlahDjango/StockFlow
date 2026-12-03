1. API Layer — Design Doctrine
2.1 Architectural position
The API is a thin orchestrator. Its only responsibilities:

Resolve actor from the request (require_warehouse_actor).

Resolve tenant and warehouse from the URL/middleware.

Parse input via serializers.

Call the correct service method.

Render output via serializers.

Return DRF response.

Nothing else. No business logic, no Model.objects.create() from a view, no field manipulation outside a service.

2.2 Directory structure
text
api/
├── urls.py
├── exceptions.py                     → register_warehouse_exceptions
├── pagination.py                     → WarehousePagination
├── throttles.py                      → 4 throttle scopes
├── filters/                          → one FilterSet per resource
│   ├── __init__.py
│   ├── assignment.py
│   ├── capacity.py
│   ├── location.py
│   ├── settings.py
│   └── warehouse.py
├── permissions/                      → one permission class per policy
│   ├── __init__.py
│   ├── base.py
│   ├── scope.py
│   ├── warehouse.py
│   ├── location.py
│   ├── assignment.py
│   ├── settings.py
│   └── capacity.py
├── serializers/                      → split by intent per resource
│   ├── __init__.py
│   ├── assignment.py
│   ├── capacity.py
│   ├── location.py
│   ├── settings.py
│   └── warehouse.py
└── views/
    ├── __init__.py
    ├── assignment.py
    ├── capacity.py
    ├── location.py
    ├── settings.py
    └── warehouse.py
2.3 URL layout
All warehouse URLs are mounted under /api/t/<slug:tenant_slug>/warehouse/:

text
POST   /warehouses/                                         create
GET    /warehouses/                                         list
GET    /warehouses/<pk>/                                    retrieve
PUT    /warehouses/<pk>/                                    full update
PATCH  /warehouses/<pk>/                                    partial update
DELETE /warehouses/<pk>/                                    soft delete
POST   /warehouses/<pk>/activate/                           lifecycle
POST   /warehouses/<pk>/deactivate/                         lifecycle
POST   /warehouses/<pk>/suspend/                            lifecycle
POST   /warehouses/<pk>/resume/                             lifecycle
POST   /warehouses/<pk>/archive/                            lifecycle
POST   /warehouses/<pk>/restore/                            lifecycle
POST   /warehouses/<pk>/set-default/                        lifecycle
POST   /warehouses/<pk>/unset-default/                      lifecycle

GET    /warehouses/<warehouse_id>/locations/                list
POST   /warehouses/<warehouse_id>/locations/                create
GET    /warehouses/<warehouse_id>/locations/<pk>/           retrieve
PUT    /warehouses/<warehouse_id>/locations/<pk>/           full update
PATCH  /warehouses/<warehouse_id>/locations/<pk>/           partial update
DELETE /warehouses/<warehouse_id>/locations/<pk>/           soft delete
GET    /warehouses/<warehouse_id>/locations/tree/           hierarchy
GET    /warehouses/<warehouse_id>/locations/defaults/       per-role defaults
POST   /warehouses/<warehouse_id>/locations/<pk>/move/      reparent
POST   /warehouses/<warehouse_id>/locations/<pk>/archive/   lifecycle
POST   /warehouses/<warehouse_id>/locations/<pk>/restore/   lifecycle
POST   /warehouses/<warehouse_id>/locations/<pk>/set-default/  role flag

GET    /warehouses/<warehouse_id>/assignments/              list
POST   /warehouses/<warehouse_id>/assignments/              assign
GET    /warehouses/<warehouse_id>/assignments/<pk>/         retrieve
DELETE /warehouses/<warehouse_id>/assignments/<pk>/         soft delete
POST   /warehouses/<warehouse_id>/assignments/bulk-assign/  bulk
POST   /warehouses/<warehouse_id>/assignments/<pk>/update-role/  role change
POST   /warehouses/<warehouse_id>/assignments/<pk>/set-primary/ primary flag
POST   /warehouses/<warehouse_id>/assignments/<pk>/suspend/   lifecycle
POST   /warehouses/<warehouse_id>/assignments/<pk>/resume/    lifecycle
POST   /warehouses/<warehouse_id>/assignments/<pk>/revoke/    lifecycle

GET    /warehouses/<warehouse_id>/capacities/               list
POST   /warehouses/<warehouse_id>/capacities/               create
GET    /warehouses/<warehouse_id>/capacities/<pk>/          retrieve
DELETE /warehouses/<warehouse_id>/capacities/<pk>/          soft delete
POST   /warehouses/<warehouse_id>/capacities/<pk>/update-limit/  limit
POST   /warehouses/<warehouse_id>/capacities/<pk>/enable/   toggle
POST   /warehouses/<warehouse_id>/capacities/<pk>/disable/  toggle
POST   /warehouses/<warehouse_id>/capacities/<pk>/reserve/  enforce
POST   /warehouses/<warehouse_id>/capacities/<pk>/release/  enforce
GET    /warehouses/<warehouse_id>/capacities/utilization/   report

GET    /warehouses/<warehouse_id>/settings/                 read
PUT    /warehouses/<warehouse_id>/settings/                 update
PATCH  /warehouses/<warehouse_id>/settings/                 partial
POST   /warehouses/<warehouse_id>/settings/reset/           reset
No v1. URL prefix is /api/t/<slug>/warehouse/. The DEFAULT_SCHEMA_CLASS handles documentation.

Nested under warehouse for subordinate resources (locations, assignments, capacities, settings) — this is intentional. The warehouse_id kwarg in the URL is exactly what WarehouseContextMiddleware reads to populate request.warehouse, so every subordinate view gets middleware-provided warehouse context for free and no header/query parameter is needed.

2.4 Serializer design rules
Rule Applied
One file per resource ✓
Split by intent — ListSerializer (compact), Serializer (full read), CreateSerializer (input), UpdateSerializer (partial), ActionSerializer (state transition) ✓
No client-writable privileged fields — tenant_id, created_by, updated_by, is_deleted, deleted_*, activated_at, suspended_at, archived_at, status (on update) ✓
status excluded from UpdateSerializer — status flows through lifecycle services only ✓
code optional on create — omitting triggers AUTO_SEQUENTIAL; providing switches to MANUAL ✓
parent as UUID or null on create/move — service resolves and validates ✓
Enum choices enforced at serializer — defensive double-check against service-layer DomainError ✓
metadata / custom JSON passed through — services validate shape/size ✓
utilization_ratio derived field — never leaks raw internal formula, always clamped to [0, ∞) ✓
user_email / user_name on assignment — read-only, sourced from select_related for N+1 avoidance ✓
2.5 Permission design rules
Three layers:

WarehouseIsAuthenticated — every view's base. Authentication gate.

WarehouseScopedPermission — checks request.warehouse against request.warehouse_scope. Empty scope = allow (platform/tenant admin path).

CanX specific permission — asserts the policy for the action via WarehouseAssertions.assert_policy.

Composition, not inheritance — get_permissions() returns [WarehouseIsAuthenticated(), WarehouseScopedPermission(), CanViewLocation()] for a view action. Each permission is testable in isolation.

Permissions and services share one source of truth — the CanX class delegates to WarehouseAssertions.assert_policy(actor, "warehouse.location.view"), which is the same assertion the service calls. A user denied at permission time would be denied at service time — no path where one gate passes and the other fails spuriously.

Object-level checks — only IsAssignedToTargetWarehouse implements has_object_permission. All other checks are collection-level; object-level authorization is enforced by the service (e.g. assert_location_in_tenant re-checks the target row).

2.6 Filter design rules
Every FilterSet exposes:

Enum filters — MultipleChoiceFilter(choices=...) for status, warehouse_type, visibility, location_type, role, unit.

FK filters — UUIDFilter(field_name="warehouse_id") and equivalents.

Boolean flags — BooleanFilter() for every model boolean.

Range filters — _min/_max for depth, capacity, used.

Datetime scopes — _after/_before for created_at, updated_at, assigned_at, revoked_at.

is_deleted — tri-state (True/False/unset), defaulting to the model's default queryset. True requires the view to use all_objects; the current views don't, but the filter is present for a future "show deleted" feature.

search — canonical Q(...) | Q(...) multi-field case-insensitive search. One per resource, no scattered per-field search.

ordering — whitelisted OrderingFilter with explicit field mapping. Clients cannot order by arbitrary model fields.

Custom method filters — subtree_of (location), has_usage (capacity), is_deleted (all). Method filters are the extension point for anything not expressible as lookup_expr.

2.7 Throttle design rules
Four scopes, all prefixed ware--:

Scope Class Applied to
ware--burst UserRateThrottle All authenticated requests (default on views)
ware--sustained UserRateThrottle All authenticated requests (companion to burst)
ware--write ScopedRateThrottle Mutating actions (create, update, destroy, archive, etc.)
ware--export ScopedRateThrottle Export actions (export, utilization on large warehouses)
Default rates match catalog's for symmetry. All four are tunable per-tenant via TenantQuota later.

2.8 Pagination
WarehousePagination subclasses DefaultPageNumberPagination from apps.common.api.pagination. Envelope shape (data + meta) matches every other app. The subclass exists solely for per-app tuning — max_page_size=200.

2.9 Exception handling
Do NOT define a per-app exception handler. All warehouse exceptions register into the shared apps.common.api.exception_registry map via register_warehouse_exceptions() in apps.py::ready(). The global handler (apps.common.api.exception_handler.stockflow_exception_handler) resolves the HTTP status from the shared map by MRO traversal, so WarehouseDomainError subclasses resolve without any per-app dispatch logic.

MRO fallback — a new WarehouseDomainError subclass that forgets to register defaults to 400 BAD_REQUEST. This is fail-safe: no warehouse exception can silently return a 500.

2.10 View design rules
Rule Applied
ViewSet, not ModelViewSet ✓ — no queryset attribute, no default get_queryset(), no accidental unscoped access
Per-action get_permissions() ✓ — no action runs without an explicit permission declaration
get_actor(request) helper ✓ — require_warehouse_actor used uniformly
Empty queryset attribute ✓ — all list access via services
Pagination via_paginate helper ✓ — one implementation per viewset, filter → paginate → serialize
No business logic ✓ — services called, serializers used, response returned
Restore passes include_deleted=True ✓ — WarehouseQueryService.get, LocationQueryService.get, AssignmentQueryService.get
