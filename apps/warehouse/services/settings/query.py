from apps.warehouse.access.assertions import WarehouseAssertions
from apps.warehouse.exceptions import SettingsNotFoundError
from apps.warehouse.models import WarehouseSettings


class SettingsQueryService:
    @staticmethod
    def get(actor, *, warehouse):
        WarehouseAssertions.assert_policy(actor, "warehouse.settings.view")
        WarehouseAssertions.assert_warehouse_in_tenant(actor, warehouse)
        settings = WarehouseSettings.objects.for_warehouse(warehouse).first()
        if settings is None:
            raise SettingsNotFoundError(details={"warehouse_id": str(warehouse.pk)})
        return settings

    @staticmethod
    def get_or_none(*, warehouse):
        if warehouse is None:
            return None
        return WarehouseSettings.objects.for_warehouse(warehouse).first()

    @staticmethod
    def effective(actor, *, warehouse):
        WarehouseAssertions.assert_policy(actor, "warehouse.settings.view")
        WarehouseAssertions.assert_warehouse_in_tenant(actor, warehouse)
        settings = WarehouseSettings.objects.for_warehouse(warehouse).first()
        if settings is None:
            raise SettingsNotFoundError(details={"warehouse_id": str(warehouse.pk)})
        return {
            "warehouse_id": str(warehouse.pk),
            "allow_negative_stock": settings.allow_negative_stock,
            "require_location_on_movement": settings.require_location_on_movement,
            "require_bin_on_movement": settings.require_bin_on_movement,
            "require_assignment_for_operations": settings.require_assignment_for_operations,
            "location_capacity_enforcement": settings.location_capacity_enforcement,
            "location_code_strategy": settings.location_code_strategy,
            "default_receiving_location_id": str(settings.default_receiving_location_id) if settings.default_receiving_location_id else None,
            "default_dispatch_location_id": str(settings.default_dispatch_location_id) if settings.default_dispatch_location_id else None,
            "default_returns_location_id": str(settings.default_returns_location_id) if settings.default_returns_location_id else None,
            "default_quarantine_location_id": str(settings.default_quarantine_location_id) if settings.default_quarantine_location_id else None,
            "barcode_prefix": settings.barcode_prefix,
            "label_template": settings.label_template,
            "operating_hours": settings.operating_hours,
            "custom_labels": settings.custom_labels,
            "custom_units": settings.custom_units,
            "custom_priorities": settings.custom_priorities,
            "custom_settings": settings.custom_settings,
        }

    @staticmethod
    def custom_map(actor, *, warehouse, field):
        WarehouseAssertions.assert_policy(actor, "warehouse.settings.view")
        WarehouseAssertions.assert_warehouse_in_tenant(actor, warehouse)
        settings = WarehouseSettings.objects.for_warehouse(warehouse).first()
        if settings is None:
            raise SettingsNotFoundError(details={"warehouse_id": str(warehouse.pk)})
        if field not in {"operating_hours", "custom_labels", "custom_units", "custom_priorities", "custom_settings"}:
            from apps.common.exceptions import DomainError
            raise DomainError("Unknown warehouse settings map field.", details={"field": field})
        return getattr(settings, field) or {}