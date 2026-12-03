
exceptions.py is now complete — the service layer will import from here. Every exception inherits DomainError from common, carries a stable code, and uses details for structured payloads. The taxonomy is split into: base catalog errors → per-resource errors (CategoryError, UnitOfMeasureError, ProductError, ProductAttributeError, ProductVariantError, ProductImageError) → specific concrete errors. The assertions.py file imports from this contract exactly as written — no renames needed.

catalog_audit.py mirrors inventory_audit.py structurally: prefix, _FALLBACK_ACTIONS map, _resolve_action, _base_metadata, one record_<entity> helper per catalog model. All events namespaced catalog.* so they're distinguishable from inventory events in the shared AuditEvent table.

No new AuditAction values needed — the generic actions (CREATE, UPDATE, SOFT_DELETE, RESTORE, EXPORT, IMPORT, POST) cover every catalog event. The specific event codes (catalog.product_published, catalog.variant_archived, etc.) live in_FALLBACK_ACTIONS and get attached as metadata["catalog_event"], exactly like inventory does. This keeps common/constants.py untouched.

record_attribute_value handles value.pk being None (pre-save) — audit target id is "" in that case, but record_audit requires the target pair together. If we ever need to audit a pre-insert attribute value, we'll call it after save() inside the service. Flag for services layer.

Tenant resolution — every record_<entity> uses tenant=tenant or <entity>.tenant, so services can pass the resolved tenant explicitly or let it fall back to the entity's FK. This matches inventory's record_movement/record_balance pattern exactly.
