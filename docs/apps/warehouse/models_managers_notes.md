What's been built
Querysets (6 files) — base.py (two abstract bases: WarehouseScopedQuerySet + WarehouseRootQuerySet/LocationScopedQuerySet/AssignmentScopedQuerySet/SettingsScopedQuerySet/CapacityScopedQuerySet), plus concrete WarehouseQuerySet, LocationQuerySet, AssignmentQuerySet, SettingsQuerySet, CapacityQuerySet. Total of ~45 reusable methods.

Managers (6 files) — base.py (WarehouseScopedManager) + concrete manager per model, each composed via .from_queryset().

Models (5 files + __init__.py) — Warehouse, WarehouseSettings, Location, UserWarehouseAssignment, WarehouseCapacity. All tenant-scoped via TenantScopedModel.

Solid points (production-grade)
Fail-closed scoping — every for_tenant / for_warehouse returns .none() when context is missing (§8.5 invariant enforced at the lowest layer).

Tenant-aware uniqueness — every unique constraint is scoped by tenant (or warehouse for locations) and filtered by is_deleted=False, so soft-deleted rows don't block re-creation of the same code/slug.

PROTECT on tenant and warehouse FKs — matches the §8.2 blueprint (TenantScopedModel + warehouse boundary both protected).

Partial unique constraints for defaults — only one is_default=True warehouse per tenant; only one default receiving/dispatch/returns/quarantine location per warehouse. Cleanly expressed with condition=models.Q(is_default=True, is_deleted=False).

Hierarchy integrity at schema level — Location.parent with PROTECT, path/depth denormalized for efficient subtree queries, self-parent/cycle guards in the validator layer.

Capacity check constraints — capacity >= 0, used >= 0, used <= capacity enforced by DB, not just service.

Assignment model enforces the warehouse-scope dimension — a user may only have one active primary assignment and one active assignment per warehouse.

Tenant-configurable settings — WarehouseSettings carries the "not hardcoded stuff" requirement: custom_labels, custom_units, custom_priorities, custom_settings, operating_hours, label_template, barcode_prefix, location_capacity_enforcement are all tenant/warehouse-configurable.

Warehouse code_strategy + Location code_strategy — supports manual, auto_sequential, auto_slug / auto_hierarchical. The policy is stored; the generation belongs to services (right separation).

Known gaps to fix before we call models "done"
These are not defects — they're the remaining items we should address at the service / API layer, but I want them in your notes now so they don't get lost:

save() overrides not present. activated_at / suspended_at / archived_at are timestamp fields but nothing currently sets them. Ownership moves to services (services/warehouse/lifecycle.py will own these timestamps) — but we should add a model-level invariant test asserting these are only ever written by service transitions, never by serializers.

Location.path / depth are not auto-populated. They're validators-guarded at the service boundary. services/location/hierarchy.py must set path = parent.path + "/" + code and depth = parent.depth + 1 under transaction.atomic() with select_for_update on the parent. Until that service exists, any direct Location.objects.create() will leave path="" — I'd add a pre_save signal as a safety net OR (preferred) enforce service-only creation via a LocationManager.create() override that raises if parent is set without going through the hierarchy service. My recommendation: service-only, no signal — it matches §9.4 ("mutating business operations belong in services").

is_default / is_default_receiving uniqueness is transaction-safe but not retry-safe. Two concurrent requests both trying to set is_default=True can race. Partial unique constraint saves us from corruption but the second request raises IntegrityError rather than a domain error. Service layer must select_for_update the warehouse row first — noted for services/warehouse/update.py.

WarehouseSettings should auto-provision. WarehouseSettings has OneToOneField(..., on_delete=CASCADE) — good — but no post_save on Warehouse creates it. Two options: (a) services/warehouse/lifecycle.py creates both in one transaction, or (b) Warehouse model gets a post_save signal. Recommendation: option (a), keeping signals out of the domain (matches accounts' pattern where signals.py is thin). This is a service concern, not a model concern — do not add a signal.

metadata and custom_settings have no size limit. A tenant could store arbitrary-sized JSON. For production stability I'd add a MaxLengthValidator (or a custom JSON-size validator) — say 16 KB per field. Defer to a validators amendment once we see the real settings shape; log it in notes.

Warehouse.code_strategy is stored but not consumed yet. Same for Location.code_strategy (note: Location currently has no code_strategy field — the strategy lives on Warehouse). When we build services/warehouse/lifecycle.py and services/location/lifecycle.py, the code generator must read warehouse.code_strategy (for warehouse codes) and warehouse.settings.location_code_strategy (for location codes). Note this explicitly — right now Location code generation is undefined.

No Assignment historical record on revoke. Revoking sets status=REVOKED but doesn't timestamp it. revoked_at field exists but nothing writes it. Service-only — flagging here.

WarehouseCapacity.location CASCADE vs PROTECT. Currently CASCADE on location — if a location is deleted, its capacities disappear silently. For auditability this should probably be PROTECT or at minimum service-guarded. Recommendation: leave as CASCADE but soft-delete path is the intended route (since Location uses TenantScopedModel soft-delete, real deletes shouldn't happen). Confirm we never hard-delete locations; if we ever do, change to PROTECT. Worth a one-line note.

Warehouse has no assignments uniqueness beyond what's in UserWarehouseAssignment. That's fine — the constraint lives in the correct model. No action needed, just noting it's intentional.

querysets/base.py exports with_deleted() on the abstract base, which means any queryset can bypass soft-delete filtering. That's useful for audit/reporting but dangerous at API layer. Rule for later: with_deleted() must never be reachable from a serializer or view queryset without an explicit include_deleted permission gate. Log it.

Verdict summary for notes.md
Status: models, querysets, managers — production-sound, service-layer integration pending.

The three layers are internally consistent, tenant-safe at the queryset layer (fail-closed), schema-enforced for the highest-risk invariants (uniqueness under soft-delete, capacity non-negativity, one-default-per-scope, tenant FK PROTECT), and support tenant-configurable behavior via WarehouseSettings without hardcoded business constants.

Deferred to service/API layers (not model defects):

State-transition timestamps (activated_at, suspended_at, archived_at, assigned_at, revoked_at) — service-owned.

Location.path / depth population — hierarchy service-owned, no signal fallback.

WarehouseSettings auto-provisioning — lifecycle service-owned, no signal fallback.

Concurrent is_default flips — select_for_update in update service.

metadata / custom_settings size caps — validators amendment.

code_strategy consumption — lifecycle services.

with_deleted() API exposure — permission-gated accessor.

Capacity location CASCADE — OK under soft-delete-only policy; revisit if hard-delete is ever introduced.
