from django.db import IntegrityError, transaction

from apps.common.exceptions import ConcurrencyError, DomainError
from apps.warehouse.access.assertions import WarehouseAssertions
from apps.warehouse.exceptions import SettingsConflictError, SettingsNotFoundError, WarehouseNotFoundError
from apps.warehouse.models import Location, Warehouse, WarehouseSettings
from apps.warehouse.services.audit.warehouse_audit import WarehouseAudit


class SettingsLifecycleService:
    @staticmethod
    @transaction.atomic
    def ensure_for_warehouse(actor, *, warehouse, request=None):
        WarehouseAssertions.assert_policy(actor, "warehouse.settings.view")
        WarehouseAssertions.assert_warehouse_in_tenant(actor, warehouse)
        locked_warehouse = Warehouse.objects.select_for_update().for_tenant(warehouse.tenant).filter(pk=warehouse.pk).first()
        if locked_warehouse is None:
            raise WarehouseNotFoundError(details={"warehouse_id": str(warehouse.pk)})
        settings = WarehouseSettings.objects.for_warehouse(locked_warehouse).first()
        if settings is not None:
            return settings
        try:
            settings = WarehouseSettings.objects.create(
                tenant=locked_warehouse.tenant,
                warehouse=locked_warehouse,
                created_by=actor.user,
                updated_by=actor.user,
            )
        except IntegrityError:
            existing = WarehouseSettings.objects.for_warehouse(locked_warehouse).first()
            if existing is not None:
                return existing
            raise ConcurrencyError("Warehouse settings could not be provisioned due to a concurrent write.")
        WarehouseAudit.record_settings(settings=settings, actor=actor.user, tenant=locked_warehouse.tenant, event_code="warehouse.settings_created", request=request)
        return settings

    @staticmethod
    @transaction.atomic
    def provision_for_new_warehouse(*, warehouse, actor_user):
        return WarehouseSettings.objects.create(
            tenant=warehouse.tenant,
            warehouse=warehouse,
            created_by=actor_user,
            updated_by=actor_user,
        )

    @staticmethod
    @transaction.atomic
    def reset_to_defaults(actor, *, settings, request=None):
        WarehouseAssertions.assert_policy(actor, "warehouse.settings.manage")
        WarehouseAssertions.assert_settings_in_tenant(actor, settings)
        locked = WarehouseSettings.objects.select_for_update().for_tenant(settings.tenant).filter(pk=settings.pk).first()
        if locked is None:
            raise SettingsNotFoundError(details={"settings_id": str(settings.pk)})
        before = SettingsLifecycleService._snapshot(locked)
        locked.allow_negative_stock = False
        locked.require_location_on_movement = True
        locked.require_bin_on_movement = False
        locked.require_assignment_for_operations = True
        locked.location_capacity_enforcement = WarehouseSettings._meta.get_field("location_capacity_enforcement").get_default()
        locked.location_code_strategy = WarehouseSettings._meta.get_field("location_code_strategy").get_default()
        locked.default_receiving_location = None
        locked.default_dispatch_location = None
        locked.default_returns_location = None
        locked.default_quarantine_location = None
        locked.barcode_prefix = ""
        locked.label_template = ""
        locked.operating_hours = {}
        locked.custom_labels = {}
        locked.custom_units = {}
        locked.custom_priorities = {}
        locked.custom_settings = {}
        locked.updated_by = actor.user
        locked.save(update_fields=[
            "allow_negative_stock", "require_location_on_movement", "require_bin_on_movement",
            "require_assignment_for_operations", "location_capacity_enforcement", "location_code_strategy",
            "default_receiving_location", "default_dispatch_location",
            "default_returns_location", "default_quarantine_location",
            "barcode_prefix", "label_template", "operating_hours",
            "custom_labels", "custom_units", "custom_priorities", "custom_settings",
            "updated_by", "updated_at",
        ])
        WarehouseAudit.record_settings(settings=locked, actor=actor.user, tenant=locked.tenant, event_code="warehouse.settings_reset", before=before, request=request)
        return locked

    @staticmethod
    def _snapshot(settings):
        return {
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