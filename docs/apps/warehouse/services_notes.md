1. Service Layer — Design Doctrine
1.1 Architectural position
Services are the only place business logic lives. Per §9.4 of the architecture blueprint:

Mutating business operations belong in services, not in serializers or view methods.

Database transactions wrap multi-record operations that must succeed or fail together.

select_for_update is used wherever concurrent requests can race for the same stock, quota, ownership, or default record.

Database constraints enforce invariants that must survive concurrent application requests.

Posted historical transactions are never silently edited — cancellation, reversal, or adjustment records.

Idempotency keys are used for retry-prone external operations.

The warehouse app's service layer is a strict implementation of these rules.

1.2 Directory structure
text
services/
├── __init__.py                          → re-exports all public services
├── warehouse/
│   ├── lifecycle.py                     → WarehouseLifecycleService
│   ├── update.py                        → WarehouseUpdateService
│   └── query.py                         → WarehouseQueryService
├── location/
│   ├── hierarchy.py                     → LocationHierarchyService
│   ├── lifecycle.py                     → LocationLifecycleService
│   ├── update.py                        → LocationUpdateService
│   └── query.py                         → LocationQueryService
├── assignment/
│   ├── lifecycle.py                     → AssignmentLifecycleService
│   ├── scope.py                         → AssignmentScopeService
│   └── query.py                         → AssignmentQueryService
├── capacity/
│   ├── lifecycle.py                     → CapacityLifecycleService
│   ├── enforce.py                       → CapacityEnforcementService
│   └── query.py                         → CapacityQueryService
├── settings/
│   ├── lifecycle.py                     → SettingsLifecycleService
│   ├── update.py                        → SettingsUpdateService
│   └── query.py                         → SettingsQueryService
└── audit/
    └── warehouse_audit.py               → WarehouseAudit (thin adapter over common.audit)
1.3 Service contracts — what every service must satisfy
Contract Rule
Authentication Every method takes actor as its first positional argument. Every method calls WarehouseAssertions.assert_policy(actor, policy_code) before doing anything else.
Tenant safety Every method calls WarehouseAssertions.assert_tenant(actor, target_tenant.pk) or a more specific assertion (assert_warehouse_in_tenant, assert_location_in_tenant, etc.) before loading or mutating data. Cross-tenant objects can never be read or written.
Atomicity Every method that writes is decorated with @transaction.atomic. Partial writes are impossible.
Concurrency Every method that can race (default-setting, status transitions, code/slug uniqueness, capacity used updates, assignment primary flips) wraps the contested row in select_for_update().
Audit Every mutating method emits exactly one WarehouseAudit.record_* call with a stable event_code, a before snapshot (for updates), and metadata describing the change.
Return shape Every method returns the persisted model instance — never a serializer-shaped dict, never None on success.
Error translation Raw IntegrityError / FieldError is always caught at the service boundary and re-raised as a domain exception (WarehouseCodeConflictError, LocationSlugConflictError, etc.).
Idempotency Restore, revoke, resume, and unset-default are safe to call twice: the second call returns the same row with no duplicate audit event for the no-op case (or with a single idempotent event for traceability, chosen per method).
1.4 Service-by-service summary
WarehouseLifecycleService
Manages the lifecycle of a Warehouse: create, activate, deactivate, suspend, resume, archive, restore, soft_delete, set_default, unset_default.

Transition map enforced via _TRANSITIONS (DRAFT→{ACTIVE, ARCHIVED}; ACTIVE→{INACTIVE, SUSPENDED, ARCHIVED}; INACTIVE→{ACTIVE, ARCHIVED}; SUSPENDED→{ACTIVE, ARCHIVED}; ARCHIVED→{DRAFT}).

Auto-provisioning of WarehouseSettings on create in the same transaction.

set_default clears the previous tenant default under select_for_update on the tenant's warehouses — the partial unique constraint uniq_warehouse_default_per_tenant is never allowed to fire.

soft_delete refuses if active locations exist — forces explicit cleanup, prevents orphaned references from inventory and procurement later.

archive forces is_default=False and stamps archived_at.

restore resets status to DRAFT to force a re-activation review (never silently returns an archived warehouse to ACTIVE).

WarehouseUpdateService
Field-level partial update with allowlist (_EDITABLE_FIELDS) and code/slug normalization.

No status field — status changes flow exclusively through WarehouseLifecycleService, preserving the transition map.

before snapshot captured only for changed fields, not the full row — keeps audit payloads proportional to change size.

IntegrityError translation — a race on code or slug becomes WarehouseCodeConflictError/WarehouseSlugConflictError, not a raw 500.

WarehouseQueryService
Read-only access with policy enforcement. Every method is scope-safe.

get, get_by_code, list, list_assigned_to_actor, default_for_tenant, count_by_status.

default_for_tenant is intentionally unprotected — used internally by other services (e.g. inventory) to resolve a fallback warehouse without asserting policy. Only callable from trusted service code, never from a view.

LocationHierarchyService
Pure hierarchy logic — no DB writes. Used by both LocationLifecycleService and LocationUpdateService.

compute_path, compute_depth — deterministic path/depth from parent + code.

assert_valid_parent — validates warehouse match, deleted-parent guard, max-depth guard, self-parent guard, descendant-cycle guard.

recompute_subtree — the only method that writes; called under select_for_update inside move().

LocationLifecycleService
Same lifecycle contract as warehouse. Additional operations: create (with hierarchy placement), move (subtree recomputation), set_default/unset_default (per-role flags), archive, restore, soft_delete.

Create requires an ACTIVE warehouse — locations can't be added to draft/suspended/archived warehouses.

move is the only place LocationHierarchyService.recompute_subtree is called. It's the highest-risk write in the domain because a bug can orphan a subtree — hence the atomic + select_for_update + full subtree recomputation in a single transaction.

set_default clears the previous default for the same role under select_for_update on the warehouse's locations, so the partial unique constraint uniq_location_default_{role}_per_warehouse never fires.

archive refuses if active children exist (terminal state — a parent location cannot be archived while it has children).

soft_delete same children guard.

LocationUpdateService
Field-level partial update + status transition.

update — same allowlist/normalization pattern as warehouse. Refuses to update ARCHIVED locations.

change_status — transition map (ACTIVE↔INACTIVE↔BLOCKED↔ARCHIVED, with ARCHIVED→ACTIVE only). Does not perform the children check — that's the responsibility of LocationLifecycleService.archive. The view routes status="archived" through archive, everything else through change_status.

Audit metadata carries metadata.change="status" for the status path, distinguishing it from field-level updates.

LocationQueryService
Read-only. get, get_by_code, get_by_barcode, list, tree, defaults, count, leaf_locations. All methods assert policy and warehouse scope.

AssignmentLifecycleService
User-to-warehouse assignment lifecycle.

assign requires an ACTIVE warehouse. Rejects duplicate ACTIVE assignments (partial unique constraint guarded by a service-layer pre-check under select_for_update). Setting is_primary=True demotes the previous primary in the same transaction.

set_primary demotes prior primary under select_for_update. Also refuses on non-ACTIVE assignments.

suspend / resume — resume re-checks the ACTIVE-duplicate constraint before restoring to prevent a race.

revoke is idempotent — calling on an already-revoked assignment returns the row and does not re-emit audit noise.

soft_delete forces status=REVOKED first — no ACTIVE assignment can ever be soft-deleted while still "active", so Assignment.objects.filter(status=ACTIVE) never returns deleted rows even without the is_deleted=False filter.

AssignmentScopeService
The only place warehouse scope is resolved. Used by:

WarehouseContextMiddleware — to populate request.warehouse_scope.

WarehouseAssertions.assert_warehouse_scope — for object-level scope checks.

Any service that needs "which warehouses can this user touch?" without loading assignment rows.

Methods: warehouse_ids_for_user, primary_warehouse_for_user, has_assignment, role_for_user.

Fail-closed semantics: all methods return an empty frozenset() or None when tenant or user is None — never a broad query.

AssignmentQueryService
Read-only list and detail for assignments. list_for_warehouse, list_for_user, get, active_assignments_count.

CapacityLifecycleService
Capacity CRUD with invariants.

create validates that custom_unit is provided when unit=CUSTOM. Locks the warehouse and location rows to prevent races.

update_limit refuses to reduce capacity below used. This makes the DB constraint capacity_used_within_capacity unreachable from the service layer — a strong Integrity guarantee.

set_enabled toggles the flag; audit event code depends on direction (capacity_enabled vs capacity_disabled).

soft_delete refuses if used > 0. Prevents silent accounting loss.

CapacityEnforcementService
The integration surface for inventory.

check(warehouse, location, unit, custom_unit, requested) — non-mutating pre-check.

reserve(...) — atomically increments used. Raises CapacityExceededError if it would exceed capacity.

release(...) — atomically decrements used. Clamps at zero (never negative).

Both reserve and release use select_for_update on the capacity row, so concurrent inventory operations serialize on the capacity record. This means inventory can call this service from its own transactions without any additional locking — the locking is encapsulated here.

CapacityQueryService
Read-only. get, list_for_warehouse, list_for_location, utilization. utilization returns JSON-safe stringified decimals, ready for the API envelope.

SettingsLifecycleService
Provisioning + reset.

ensure_for_warehouse — idempotent. Safe to call from any service that needs the settings object without assuming provisioning already happened.

provision_for_new_warehouse — non-audited helper used inside WarehouseLifecycleService.create (which already emits its own warehouse.settings_created).

reset_to_defaults — full-field reset to _meta.get_field(...).get_default() values (never hardcoded literals), with a complete before snapshot for audit.

SettingsUpdateService
Field-level partial update with allowlist, enum validation, location-reference resolution, and JSON structure validation.

_assert_editable — rejects unknown fields AND WAREHOUSE_IMMUTABLE_SETTINGS even if a caller sneaks them in.

_resolve_location — same-warehouse + not-deleted enforcement. Location FKs are only writable via this path.

set_default_location — convenience wrapper that accepts a Location instance, not an ID, so the view must resolve via LocationQueryService.get first (ensuring warehouse.location.view is checked before settings mutation).

set_custom_map — accepts JSON dict, validated by validate_settings_custom_keys.

SettingsQueryService
get, get_or_none, effective, custom_map.

effective — flat dict snapshot for downstream apps (inventory, procurement, sales) to consume. This is the canonical read shape for cross-app settings.

get_or_none — non-asserting helper for internal use only. Never exposed to the API.

WarehouseAudit
Thin adapter over apps.common.services.audit.record_audit. All warehouse audit events flow through this class.

_FALLBACK_ACTIONS — maps event codes to AuditAction enum values (CREATE, UPDATE, SOFT_DELETE, RESTORE, EXPORT, IMPORT, POST). New event codes default to UPDATE, so adding a new event is safe without a mapping change.

_base_metadata — injects warehouse_event into every metadata payload, making audit events trivially filterable by domain.

Convenience recorders — record_warehouse, record_settings, record_location, record_assignment, record_capacity, record_security. Each one extracts the tenant from the target instance (or accepts an explicit tenant for security events).

1.5 Cross-cutting invariants enforced at the service layer
Invariant Enforced by Failure mode
Tenant FK cannot be written by client No serializer exposes tenant; services set it from actor's context DomainError("tenant_context_missing")
Cross-tenant reads impossible for_tenant() fail-closed queryset .none() returns
Cross-tenant writes impossible assert_warehouse_in_tenant / assert_location_in_tenant before every write WarehousePermissionDenied
Warehouse scope enforced assert_warehouse_scope (via AssignmentScopeService) WarehouseScopeDenied
Default flags have exactly one winner Partial unique constraints + select_for_update demotion in services WarehouseAlreadyDefaultError, or silent demotion of previous holder
Status transitions cannot be bypassed _TRANSITIONS map in lifecycle services WarehouseStateTransitionError, InvalidStateTransition
Location subtree cycles impossible assert_valid_parent (self-parent + descendant guard) LocationParentInvalidError / LocationHierarchyError
Capacity never negative DB check + CapacityLifecycleService.update_limit refusal + CapacityEnforcementService.release clamp CapacityExceededError, DomainError
Soft-delete requires cleanup soft_delete refuses when active children exist DomainError
Every mutation is audited Every @transaction.atomic service ends with one WarehouseAudit.record_* call Covered by tests/integration/test_audit_integration.py (planned)
