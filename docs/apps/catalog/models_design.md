ProductAttribute.value_type has choices=[] — it needs to import AttributeValueType from constants.py. I left it as a placeholder intentionally so we don't accidentally hardcode it before confirming: attributes are tenant-customizable (per your "custom catalog app" requirement), so value_type may eventually be a tenant-defined lookup rather than a fixed enum. Flag now, resolve before migration.

Category.save() path logic — the second save for path is deliberate: path includes the DB-assigned pk, which doesn't exist until after the first insert. This is the standard materialized-path pattern for PostgreSQL without ltree. It does two writes on insert — acceptable trade-off for subtree queries via path__startswith. If you want to avoid the double write, we move to ltree or a closure table; say the word.

Partial unique constraints — every UniqueConstraint uses condition=Q(is_deleted=False), so soft-deleted rows don't block re-creating the same SKU/slug/code. This is critical for your "SKU registry" integrity layer.

Product.low_stock() / quantity_on_hand — deliberately not on Product. Low-stock detection belongs to Inventory's balance projection. The low_stock_threshold and reorder_point fields here are just policy inputs; the actual comparison runs against inventory's StockBalance. This keeps Catalog decoupled from Inventory.

ProductAttributeValue has the two-check constraints (requires_product_or_variant, not_both) — this is the invariant that prevents orphan or ambiguous attribute values. Protected by DB, not just serializer.

Product.save() raises if sku is missing — SKU is not auto-generated at model level. If tenants can have auto-generated SKUs, that's a services/integrity/sku_registry.py policy decision, not a model default.

ProductImage.role is hardcoded as a CharField with no choices — same logic as value_type: image roles may become tenant-configurable. Confirm before we decide whether to make it a TextChoices enum or a tenant lookup.

No AttributeValueType import in product_attribute.py and no ProductImageRole import in product_image.py — both are deferred intentionally pending your call on tenant-customizable enums.

Product.tags and metadata JSONFields are tenant-flexible extension points. metadata on every model is the tenant-customization hook: tenants can store their own key-value pairs without schema migrations. This is the concrete answer to your "custom catalog app" requirement.

db_table explicitly set on every model — catalog_category, not catalog_category auto-derived. Keeps migrations stable and avoids Django's default app-label + model-name behavior surprising you during future schema moves.
