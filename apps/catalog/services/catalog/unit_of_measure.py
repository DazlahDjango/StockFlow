# apps/catalog/services/catalog/unit_of_measure.py

from django.db import transaction

from apps.catalog.access.assertions import CatalogAssertions
from apps.catalog.constants import CATALOG_DEFAULT_STATUS, CATALOG_DEFAULT_UOM_TYPE, CatalogStatus
from apps.catalog.exceptions import UnitOfMeasureInUseError, UnitOfMeasureNotFoundError
from apps.catalog.models import UnitOfMeasure
from apps.catalog.services.audit import CatalogAudit
from apps.catalog.validators import validate_catalog_name, validate_uom_code, validate_uom_symbol

__all__ = ["UnitOfMeasureService"]


class UnitOfMeasureService:
    @staticmethod
    def _ensure_unique_code(tenant, code, *, exclude_pk=None):
        qs = UnitOfMeasure.objects.all_objects().for_tenant(tenant).by_code(code)
        if exclude_pk is not None:
            qs = qs.exclude(pk=exclude_pk)
        existing = qs.first()
        if existing is not None:
            from apps.catalog.exceptions import SkuAlreadyExistsError
            raise SkuAlreadyExistsError(details={"scope": "uom_code", "code": code, "id": str(existing.pk)})
        return code

    @staticmethod
    @transaction.atomic
    def create_unit_of_measure(*, actor, tenant, payload, request=None):
        CatalogAssertions.assert_tenant(actor, tenant.id)
        CatalogAssertions.assert_policy(actor, "catalog.unit_of_measure.create")
        name = validate_catalog_name(payload.get("name"))
        code = validate_uom_code(payload.get("code"))
        UnitOfMeasureService._ensure_unique_code(tenant, code)
        uom = UnitOfMeasure.objects.create(
            tenant=tenant,
            name=name,
            code=code,
            symbol=validate_uom_symbol(payload.get("symbol")) or "",
            uom_type=payload.get("uom_type", CATALOG_DEFAULT_UOM_TYPE),
            status=payload.get("status", CATALOG_DEFAULT_STATUS),
            is_base_unit=bool(payload.get("is_base_unit", False)),
            is_default=bool(payload.get("is_default", False)),
            conversion_factor=payload.get("conversion_factor", 1),
            precision=payload.get("precision", 2) or 2,
            display_order=payload.get("display_order", 0) or 0,
            metadata=payload.get("metadata"),
            created_by=actor.user if hasattr(actor, "user") else None,
            updated_by=actor.user if hasattr(actor, "user") else None,
        )
        CatalogAudit.record_unit_of_measure(unit_of_measure=uom, actor=actor, tenant=tenant, event_code="catalog.uom_created", request=request)
        return uom

    @staticmethod
    @transaction.atomic
    def update_unit_of_measure(*, actor, tenant, unit_of_measure, payload, request=None):
        CatalogAssertions.assert_tenant(actor, tenant.id)
        CatalogAssertions.assert_policy(actor, "catalog.unit_of_measure.update")
        CatalogAssertions.assert_unit_of_measure_in_tenant(actor, unit_of_measure)
        before = unit_of_measure
        if "name" in payload:
            unit_of_measure.name = validate_catalog_name(payload["name"])
        if "code" in payload:
            code = validate_uom_code(payload["code"])
            UnitOfMeasureService._ensure_unique_code(tenant, code, exclude_pk=unit_of_measure.pk)
            unit_of_measure.code = code
        if "symbol" in payload:
            unit_of_measure.symbol = validate_uom_symbol(payload["symbol"]) or ""
        if "uom_type" in payload:
            unit_of_measure.uom_type = payload["uom_type"]
        if "status" in payload:
            unit_of_measure.status = payload["status"]
        if "is_base_unit" in payload:
            unit_of_measure.is_base_unit = bool(payload["is_base_unit"])
        if "is_default" in payload:
            unit_of_measure.is_default = bool(payload["is_default"])
        if "conversion_factor" in payload:
            unit_of_measure.conversion_factor = payload["conversion_factor"]
        if "precision" in payload:
            unit_of_measure.precision = payload["precision"] or 2
        if "display_order" in payload:
            unit_of_measure.display_order = payload["display_order"] or 0
        if "metadata" in payload:
            unit_of_measure.metadata = payload["metadata"]
        unit_of_measure.updated_by = actor.user if hasattr(actor, "user") else None
        unit_of_measure.save()
        CatalogAudit.record_unit_of_measure(unit_of_measure=unit_of_measure, actor=actor, tenant=tenant, event_code="catalog.uom_updated", before=before, request=request)
        return unit_of_measure

    @staticmethod
    @transaction.atomic
    def soft_delete_unit_of_measure(*, actor, tenant, unit_of_measure, request=None):
        CatalogAssertions.assert_tenant(actor, tenant.id)
        CatalogAssertions.assert_policy(actor, "catalog.unit_of_measure.delete")
        CatalogAssertions.assert_unit_of_measure_in_tenant(actor, unit_of_measure)
        if unit_of_measure.products.filter(is_deleted=False).exists():
            raise UnitOfMeasureInUseError(details={"unit_of_measure_id": str(unit_of_measure.pk)})
        before = unit_of_measure
        unit_of_measure.soft_delete(by=actor.user if hasattr(actor, "user") else None)
        CatalogAudit.record_unit_of_measure(unit_of_measure=unit_of_measure, actor=actor, tenant=tenant, event_code="catalog.uom_deleted", before=before, request=request)
        return unit_of_measure

    @staticmethod
    @transaction.atomic
    def restore_unit_of_measure(*, actor, tenant, unit_of_measure, request=None):
        CatalogAssertions.assert_tenant(actor, tenant.id)
        CatalogAssertions.assert_policy(actor, "catalog.unit_of_measure.restore")
        CatalogAssertions.assert_unit_of_measure_in_tenant(actor, unit_of_measure)
        before = unit_of_measure
        unit_of_measure.restore()
        unit_of_measure.updated_by = actor.user if hasattr(actor, "user") else None
        unit_of_measure.save(update_fields=["updated_by", "updated_at"])
        CatalogAudit.record_unit_of_measure(unit_of_measure=unit_of_measure, actor=actor, tenant=tenant, event_code="catalog.uom_restored", before=before, request=request)
        return unit_of_measure

    @staticmethod
    def get_unit_of_measure(*, actor, tenant, unit_of_measure_id):
        CatalogAssertions.assert_tenant(actor, tenant.id)
        CatalogAssertions.assert_policy(actor, "catalog.unit_of_measure.view")
        try:
            uom = UnitOfMeasure.objects.for_tenant(tenant).filter(pk=unit_of_measure_id).first()
        except (ValueError, TypeError):
            uom = None
        if uom is None:
            raise UnitOfMeasureNotFoundError(details={"unit_of_measure_id": str(unit_of_measure_id)})
        return uom

    @staticmethod
    def list_units_of_measure(*, actor, tenant, filters=None, search=None):
        CatalogAssertions.assert_tenant(actor, tenant.id)
        CatalogAssertions.assert_policy(actor, "catalog.unit_of_measure.view")
        qs = UnitOfMeasure.objects.for_tenant(tenant)
        if filters:
            if filters.get("uom_type"):
                qs = qs.by_type(filters["uom_type"])
            if filters.get("status"):
                qs = qs.filter(status=filters["status"])
            if filters.get("is_base_unit") is not None:
                qs = qs.filter(is_base_unit=bool(filters["is_base_unit"]))
        if search:
            qs = qs.search(search)
        return qs.ordered()