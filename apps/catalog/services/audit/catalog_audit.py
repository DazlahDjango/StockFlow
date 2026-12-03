# apps/catalog/services/audit/catalog_audit.py

from apps.common.constants import AuditAction
from apps.common.services.audit import record_audit, record_security_event

__all__ = ["CatalogAudit", "CATALOG_AUDIT_TARGET_PREFIX"]

CATALOG_AUDIT_TARGET_PREFIX = "catalog"

_FALLBACK_ACTIONS = {
    "catalog.category_created": AuditAction.CREATE,
    "catalog.category_updated": AuditAction.UPDATE,
    "catalog.category_archived": AuditAction.SOFT_DELETE,
    "catalog.category_restored": AuditAction.RESTORE,
    "catalog.category_deleted": AuditAction.SOFT_DELETE,
    "catalog.uom_created": AuditAction.CREATE,
    "catalog.uom_updated": AuditAction.UPDATE,
    "catalog.uom_deleted": AuditAction.SOFT_DELETE,
    "catalog.uom_restored": AuditAction.RESTORE,
    "catalog.product_created": AuditAction.CREATE,
    "catalog.product_updated": AuditAction.UPDATE,
    "catalog.product_published": AuditAction.UPDATE,
    "catalog.product_discontinued": AuditAction.UPDATE,
    "catalog.product_archived": AuditAction.SOFT_DELETE,
    "catalog.product_restored": AuditAction.RESTORE,
    "catalog.product_deleted": AuditAction.SOFT_DELETE,
    "catalog.product_sku_assigned": AuditAction.UPDATE,
    "catalog.attribute_created": AuditAction.CREATE,
    "catalog.attribute_updated": AuditAction.UPDATE,
    "catalog.attribute_deleted": AuditAction.SOFT_DELETE,
    "catalog.attribute_restored": AuditAction.RESTORE,
    "catalog.attribute_value_set": AuditAction.UPDATE,
    "catalog.attribute_value_removed": AuditAction.DELETE,
    "catalog.variant_created": AuditAction.CREATE,
    "catalog.variant_updated": AuditAction.UPDATE,
    "catalog.variant_archived": AuditAction.SOFT_DELETE,
    "catalog.variant_restored": AuditAction.RESTORE,
    "catalog.variant_deleted": AuditAction.SOFT_DELETE,
    "catalog.image_added": AuditAction.CREATE,
    "catalog.image_updated": AuditAction.UPDATE,
    "catalog.image_removed": AuditAction.DELETE,
    "catalog.image_primary_set": AuditAction.UPDATE,
    "catalog.sku_policy_updated": AuditAction.UPDATE,
    "catalog.reconciliation_completed": AuditAction.POST,
    "catalog.export_generated": AuditAction.EXPORT,
    "catalog.import_completed": AuditAction.IMPORT,
}


class CatalogAudit:
    TARGET_CATEGORY = f"{CATALOG_AUDIT_TARGET_PREFIX}.category"
    TARGET_UNIT_OF_MEASURE = f"{CATALOG_AUDIT_TARGET_PREFIX}.unit_of_measure"
    TARGET_PRODUCT = f"{CATALOG_AUDIT_TARGET_PREFIX}.product"
    TARGET_ATTRIBUTE = f"{CATALOG_AUDIT_TARGET_PREFIX}.product_attribute"
    TARGET_ATTRIBUTE_VALUE = f"{CATALOG_AUDIT_TARGET_PREFIX}.product_attribute_value"
    TARGET_VARIANT = f"{CATALOG_AUDIT_TARGET_PREFIX}.product_variant"
    TARGET_IMAGE = f"{CATALOG_AUDIT_TARGET_PREFIX}.product_image"

    @staticmethod
    def _resolve_action(event_code):
        return _FALLBACK_ACTIONS.get(event_code, AuditAction.UPDATE)

    @staticmethod
    def _base_metadata(event_code, metadata):
        payload = {"catalog_event": event_code}
        if metadata:
            payload.update(metadata)
        return payload

    @classmethod
    def record(cls, *, event_code, actor=None, tenant=None, target_type=None, target_id=None, before=None, after=None, metadata=None, request=None):
        return record_audit(
            action=cls._resolve_action(event_code),
            actor=actor,
            tenant=tenant,
            target_type=target_type,
            target_id=target_id,
            before=before,
            after=after,
            metadata=cls._base_metadata(event_code, metadata),
            request=request,
        )

    @classmethod
    def record_category(cls, *, category, actor=None, tenant=None, event_code, before=None, metadata=None, request=None):
        return cls.record(
            event_code=event_code,
            actor=actor,
            tenant=tenant or category.tenant,
            target_type=cls.TARGET_CATEGORY,
            target_id=str(category.pk),
            before=before,
            after=category,
            metadata=metadata,
            request=request,
        )

    @classmethod
    def record_unit_of_measure(cls, *, unit_of_measure, actor=None, tenant=None, event_code, before=None, metadata=None, request=None):
        return cls.record(
            event_code=event_code,
            actor=actor,
            tenant=tenant or unit_of_measure.tenant,
            target_type=cls.TARGET_UNIT_OF_MEASURE,
            target_id=str(unit_of_measure.pk),
            before=before,
            after=unit_of_measure,
            metadata=metadata,
            request=request,
        )

    @classmethod
    def record_product(cls, *, product, actor=None, tenant=None, event_code, before=None, metadata=None, request=None):
        return cls.record(
            event_code=event_code,
            actor=actor,
            tenant=tenant or product.tenant,
            target_type=cls.TARGET_PRODUCT,
            target_id=str(product.pk),
            before=before,
            after=product,
            metadata=metadata,
            request=request,
        )

    @classmethod
    def record_attribute(cls, *, attribute, actor=None, tenant=None, event_code, before=None, metadata=None, request=None):
        return cls.record(
            event_code=event_code,
            actor=actor,
            tenant=tenant or attribute.tenant,
            target_type=cls.TARGET_ATTRIBUTE,
            target_id=str(attribute.pk),
            before=before,
            after=attribute,
            metadata=metadata,
            request=request,
        )

    @classmethod
    def record_attribute_value(cls, *, value, actor=None, tenant=None, event_code, before=None, metadata=None, request=None):
        return cls.record(
            event_code=event_code,
            actor=actor,
            tenant=tenant or value.tenant,
            target_type=cls.TARGET_ATTRIBUTE_VALUE,
            target_id=str(value.pk) if value.pk else "",
            before=before,
            after=value,
            metadata=metadata,
            request=request,
        )

    @classmethod
    def record_variant(cls, *, variant, actor=None, tenant=None, event_code, before=None, metadata=None, request=None):
        return cls.record(
            event_code=event_code,
            actor=actor,
            tenant=tenant or variant.tenant,
            target_type=cls.TARGET_VARIANT,
            target_id=str(variant.pk),
            before=before,
            after=variant,
            metadata=metadata,
            request=request,
        )

    @classmethod
    def record_image(cls, *, image, actor=None, tenant=None, event_code, before=None, metadata=None, request=None):
        return cls.record(
            event_code=event_code,
            actor=actor,
            tenant=tenant or image.tenant,
            target_type=cls.TARGET_IMAGE,
            target_id=str(image.pk),
            before=before,
            after=image,
            metadata=metadata,
            request=request,
        )

    @classmethod
    def record_security(cls, *, actor=None, tenant=None, event_code="catalog.security_event", target=None, metadata=None, request=None):
        return record_security_event(
            action=cls._resolve_action(event_code),
            actor=actor,
            tenant=tenant,
            target=target,
            metadata=cls._base_metadata(event_code, metadata),
            request=request,
        )