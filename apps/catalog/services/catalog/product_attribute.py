# apps/catalog/services/catalog/product_attribute.py

from django.db import transaction

from apps.catalog.access.assertions import CatalogAssertions
from apps.catalog.constants import CATALOG_DEFAULT_ATTRIBUTE_SCOPE, CATALOG_DEFAULT_STATUS
from apps.catalog.exceptions import (
    AttributeRequiredError,
    AttributeScopeMismatchError,
    AttributeValueTypeMismatchError,
    ProductAttributeNotFoundError,
)
from apps.catalog.models import ProductAttribute, ProductAttributeValue
from apps.catalog.services.audit import CatalogAudit
from apps.catalog.validators import validate_attribute_code, validate_catalog_name

__all__ = ["ProductAttributeService", "ProductAttributeValueService"]


class ProductAttributeService:
    @staticmethod
    def _ensure_unique_code(tenant, code, *, exclude_pk=None):
        qs = ProductAttribute.objects.all_objects().for_tenant(tenant).by_code(code)
        if exclude_pk is not None:
            qs = qs.exclude(pk=exclude_pk)
        existing = qs.first()
        if existing is not None:
            from apps.catalog.exceptions import SkuAlreadyExistsError
            raise SkuAlreadyExistsError(details={"scope": "attribute_code", "code": code, "id": str(existing.pk)})
        return code

    @staticmethod
    @transaction.atomic
    def create_attribute(*, actor, tenant, payload, request=None):
        CatalogAssertions.assert_tenant(actor, tenant.id)
        CatalogAssertions.assert_policy(actor, "catalog.product_attribute.create")
        name = validate_catalog_name(payload.get("name"))
        code = validate_attribute_code(payload.get("code"))
        ProductAttributeService._ensure_unique_code(tenant, code)
        attribute = ProductAttribute.objects.create(
            tenant=tenant,
            name=name,
            code=code,
            description=payload.get("description", "") or "",
            scope=payload.get("scope", CATALOG_DEFAULT_ATTRIBUTE_SCOPE),
            value_type=payload.get("value_type"),
            status=payload.get("status", CATALOG_DEFAULT_STATUS),
            is_required=bool(payload.get("is_required", False)),
            is_filterable=bool(payload.get("is_filterable", False)),
            is_variant_defining=bool(payload.get("is_variant_defining", False)),
            display_order=payload.get("display_order", 0) or 0,
            default_value=payload.get("default_value", "") or "",
            allowed_values=payload.get("allowed_values"),
            validation_rules=payload.get("validation_rules"),
            metadata=payload.get("metadata"),
            created_by=actor.user if hasattr(actor, "user") else None,
            updated_by=actor.user if hasattr(actor, "user") else None,
        )
        CatalogAudit.record_attribute(attribute=attribute, actor=actor, tenant=tenant, event_code="catalog.attribute_created", request=request)
        return attribute

    @staticmethod
    @transaction.atomic
    def update_attribute(*, actor, tenant, attribute, payload, request=None):
        CatalogAssertions.assert_tenant(actor, tenant.id)
        CatalogAssertions.assert_policy(actor, "catalog.product_attribute.update")
        CatalogAssertions.assert_attribute_in_tenant(actor, attribute)
        before = attribute
        if "name" in payload:
            attribute.name = validate_catalog_name(payload["name"])
        if "code" in payload:
            code = validate_attribute_code(payload["code"])
            if code != attribute.code:
                ProductAttributeService._ensure_unique_code(tenant, code, exclude_pk=attribute.pk)
                attribute.code = code
        for field in (
            "description",
            "scope",
            "value_type",
            "status",
            "is_required",
            "is_filterable",
            "is_variant_defining",
            "display_order",
            "default_value",
            "allowed_values",
            "validation_rules",
            "metadata",
        ):
            if field in payload:
                setattr(attribute, field, payload[field])
        attribute.updated_by = actor.user if hasattr(actor, "user") else None
        attribute.save()
        CatalogAudit.record_attribute(attribute=attribute, actor=actor, tenant=tenant, event_code="catalog.attribute_updated", before=before, request=request)
        return attribute

    @staticmethod
    @transaction.atomic
    def soft_delete_attribute(*, actor, tenant, attribute, request=None):
        CatalogAssertions.assert_tenant(actor, tenant.id)
        CatalogAssertions.assert_policy(actor, "catalog.product_attribute.delete")
        CatalogAssertions.assert_attribute_in_tenant(actor, attribute)
        before = attribute
        attribute.soft_delete(by=actor.user if hasattr(actor, "user") else None)
        CatalogAudit.record_attribute(attribute=attribute, actor=actor, tenant=tenant, event_code="catalog.attribute_deleted", before=before, request=request)
        return attribute

    @staticmethod
    @transaction.atomic
    def restore_attribute(*, actor, tenant, attribute, request=None):
        CatalogAssertions.assert_tenant(actor, tenant.id)
        CatalogAssertions.assert_policy(actor, "catalog.product_attribute.manage")
        CatalogAssertions.assert_attribute_in_tenant(actor, attribute)
        before = attribute
        attribute.restore()
        attribute.updated_by = actor.user if hasattr(actor, "user") else None
        attribute.save(update_fields=["updated_by", "updated_at"])
        CatalogAudit.record_attribute(attribute=attribute, actor=actor, tenant=tenant, event_code="catalog.attribute_restored", before=before, request=request)
        return attribute

    @staticmethod
    def get_attribute(*, actor, tenant, attribute_id):
        CatalogAssertions.assert_tenant(actor, tenant.id)
        CatalogAssertions.assert_policy(actor, "catalog.product_attribute.view")
        try:
            attribute = ProductAttribute.objects.for_tenant(tenant).filter(pk=attribute_id).first()
        except (ValueError, TypeError):
            attribute = None
        if attribute is None:
            raise ProductAttributeNotFoundError(details={"attribute_id": str(attribute_id)})
        return attribute

    @staticmethod
    def list_attributes(*, actor, tenant, filters=None, search=None):
        CatalogAssertions.assert_tenant(actor, tenant.id)
        CatalogAssertions.assert_policy(actor, "catalog.product_attribute.view")
        qs = ProductAttribute.objects.for_tenant(tenant)
        if filters:
            if filters.get("scope"):
                qs = qs.by_scope(filters["scope"])
            if filters.get("value_type"):
                qs = qs.by_value_type(filters["value_type"])
            if filters.get("status"):
                qs = qs.filter(status=filters["status"])
            if filters.get("is_required") is not None:
                qs = qs.filter(is_required=bool(filters["is_required"]))
            if filters.get("is_filterable") is not None:
                qs = qs.filter(is_filterable=bool(filters["is_filterable"]))
        if search:
            qs = qs.search(search)
        return qs.ordered()


class ProductAttributeValueService:
    @staticmethod
    def _validate_value_payload(attribute, payload):
        value_text = payload.get("value_text", "") or ""
        value_number = payload.get("value_number")
        value_boolean = payload.get("value_boolean")
        value_date = payload.get("value_date")
        value_datetime = payload.get("value_datetime")
        value_json = payload.get("value_json")
        value_type = attribute.value_type
        if attribute.is_required and not any([value_text, value_number is not None, value_boolean is not None, value_date, value_datetime, value_json]):
            raise AttributeRequiredError(details={"attribute_id": str(attribute.pk)})
        if value_type in ("text", "select", "multi_select", "color") and value_number is not None:
            raise AttributeValueTypeMismatchError(details={"attribute_id": str(attribute.pk), "value_type": value_type})
        if value_type in ("number", "decimal") and value_number is None:
            raise AttributeValueTypeMismatchError(details={"attribute_id": str(attribute.pk), "value_type": value_type})
        if value_type == "boolean" and value_boolean is None:
            raise AttributeValueTypeMismatchError(details={"attribute_id": str(attribute.pk), "value_type": value_type})
        if value_type == "date" and value_date is None:
            raise AttributeValueTypeMismatchError(details={"attribute_id": str(attribute.pk), "value_type": value_type})
        if value_type == "datetime" and value_datetime is None:
            raise AttributeValueTypeMismatchError(details={"attribute_id": str(attribute.pk), "value_type": value_type})
        return {
            "value_text": value_text,
            "value_number": value_number,
            "value_boolean": value_boolean,
            "value_date": value_date,
            "value_datetime": value_datetime,
            "value_json": value_json,
        }

    @staticmethod
    @transaction.atomic
    def set_attribute_value(*, actor, tenant, attribute, product=None, variant=None, payload=None, request=None):
        CatalogAssertions.assert_tenant(actor, tenant.id)
        CatalogAssertions.assert_policy(actor, "catalog.product_attribute.update")
        CatalogAssertions.assert_attribute_in_tenant(actor, attribute)
        CatalogAssertions.assert_attribute_scope_matches_value(attribute, product=product, variant=variant)
        if product is not None:
            CatalogAssertions.assert_product_in_tenant(actor, product)
        if variant is not None:
            CatalogAssertions.assert_variant_in_tenant(actor, variant)
            if product is not None:
                CatalogAssertions.assert_variant_belongs_to_product(variant, product)
        fields = ProductAttributeValueService._validate_value_payload(attribute, payload or {})
        qs = ProductAttributeValue.objects.for_tenant(tenant).for_attribute(attribute)
        if product is not None:
            qs = qs.for_product(product)
        if variant is not None:
            qs = qs.for_variant(variant)
        existing = qs.first()
        before = existing
        if existing is None:
            value = ProductAttributeValue.objects.create(
                tenant=tenant,
                attribute=attribute,
                product=product,
                variant=variant,
                display_order=(payload or {}).get("display_order", 0) or 0,
                metadata=(payload or {}).get("metadata"),
                created_by=actor.user if hasattr(actor, "user") else None,
                updated_by=actor.user if hasattr(actor, "user") else None,
                **fields,
            )
        else:
            for key, val in fields.items():
                setattr(existing, key, val)
            if "display_order" in (payload or {}):
                existing.display_order = (payload or {}).get("display_order") or 0
            if "metadata" in (payload or {}):
                existing.metadata = (payload or {}).get("metadata")
            existing.updated_by = actor.user if hasattr(actor, "user") else None
            existing.save()
            value = existing
        CatalogAudit.record_attribute_value(value=value, actor=actor, tenant=tenant, event_code="catalog.attribute_value_set", before=before, request=request)
        return value

    @staticmethod
    @transaction.atomic
    def remove_attribute_value(*, actor, tenant, value, request=None):
        CatalogAssertions.assert_tenant(actor, tenant.id)
        CatalogAssertions.assert_policy(actor, "catalog.product_attribute.update")
        before = value
        value.soft_delete(by=actor.user if hasattr(actor, "user") else None)
        CatalogAudit.record_attribute_value(value=value, actor=actor, tenant=tenant, event_code="catalog.attribute_value_removed", before=before, request=request)
        return value