services/integrity/sku_registry.py and services/lifecycle/* are imported by these services but not yet written. SkuRegistry is used by ProductService and ProductVariantService for SKU/barcode claims; ReferenceGuard, ActivationService, ArchivingService, SoftDeleteService are re-exported from services/__init__.py. Those are the next files to produce — they're referenced here so the services layer is already wired correctly, not stubbed.

ProductAttributeService._ensure_unique_code and UnitOfMeasureService._ensure_unique_code raise SkuAlreadyExistsError for uniqueness violations because the shared error taxonomy only has SkuAlreadyExistsError/SlugAlreadyExistsError/BarcodeAlreadyExistsError. If you want dedicated UomCodeAlreadyExistsError / AttributeCodeAlreadyExistsError, that's a 2-line addition to exceptions.py — say the word and I'll amend.

Attribute value_type is passed straight through from payload (no enum enforcement at model level, as flagged earlier). ProductAttributeValueService._validate_value_payload does the actual runtime validation — matches the "tenants customize attributes" requirement, and if value_type becomes a tenant lookup, only this one method needs updating.

SkuRegistry contract assumed here: assert_product_sku_available(tenant, sku, exclude_pk=None), assert_variant_sku_available(...), assert_barcode_available(...), claim_product_sku(tenant, sku, product), claim_variant_sku(...), release_product_sku(tenant, product), release_variant_sku(tenant, variant). If your intended registry API differs, tell me before I write it so I match your expectations exactly.

Category.save() already handles path/depth on save, so services don't recompute them — the model layer owns that invariant.

Audit is always called after a successful save, inside the same transaction — rollback safety guaranteed.

No HTTP concern leaks into services — no DRF serializers, no request.data. Only request=None for audit context (IP/UA). This matches the §9.4 rule ("mutating business operations belong in services, not serializers or view methods").

SkuRegistry.release_*are intentional no-ops. The integrity model is claim on create, verify on restore rather than reserve/release — release doesn't need to mutate any state because SKU uniqueness is enforced by the DB partial unique constraint (tenant + sku + is_deleted=False) and re-checked by assert_*_available on restore. Release exists so callers have a stable API surface and so we can swap in a real registry (a SkuClaim table) later without touching product/variant services. If you want a real claim table now, say so and I'll write the model + migration + manager.

ReferenceGuard consolidates the cross-model integrity checks that soft_delete.py, archiving.py, and the main services all need. It's the single source of truth for "is this row still referenced?" — services use assert_*_deletable(), and the boolean helpers (**has**) are available for API-level can_delete hints without raising.

ArchivingService.cascade_archive_product vs archive_product — the plain version doesn't cascade to variants (matches the product service's existing archive_product), the cascade version explicitly discontinues all variants first. Both are exposed so callers pick the policy; the cascade one is what you want for full product retirement.

ActivationService is deliberately separate from the main CRUD services — lifecycle transitions (draft↔active↔inactive) are the highest-frequency state changes and having them isolated makes the audit trail and permission checks easier to review in one place. Note: this duplicates a few methods that already exist on ProductService / ProductVariantService — the main services should delegate to ActivationService for those specific transitions rather than duplicating logic. Flag for cleanup when we revisit those files.

SoftDeleteService duplicates the soft-delete methods on the main services (again, ProductService.soft_delete_product, etc.). Same delegation note applies — once you confirm which surface you want to be canonical, I'll refactor the main services to call into this layer so there's exactly one implementation path.

SkuRegistry.assert_barcode_available checks both product and variant barcodes in one call. That's the correct invariant — a barcode must be unique across the whole tenant catalog, not just within products or variants. This is stricter than the per-model constraints (uniq_product_barcode_per_tenant and uniq_variant_barcode_per_tenant) — the model constraints won't catch a product barcode colliding with a variant barcode. If you want DB-level enforcement of the cross-table invariant, we need a shared barcode registry table; say the word and I'll add it.
