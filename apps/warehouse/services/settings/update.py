from django.db import IntegrityError, transaction

from apps.common.exceptions import ConcurrencyError, DomainError
from apps.warehouse.access.assertions import WarehouseAssertions
from apps.warehouse.constants import LocationCapacityEnforcement, LocationCodeStrategy, WAREHOUSE_IMMUTABLE_SETTINGS
from apps.warehouse.exceptions import LocationNotFoundError, SettingsNotFoundError
from apps.warehouse.models import Location, WarehouseSettings
from apps.warehouse.services.audit.warehouse_audit import WarehouseAudit
from apps.warehouse.validators import validate_settings_custom_keys


_BOOLEAN_FIELDS = frozenset({
    "allow_negative_stock",
    "require_location_on_movement",
    "require_bin_on_movement",
    "require_assignment_for_operations",
})

_ENUM_FIELDS = {
    "location_capacity_enforcement": LocationCapacityEnforcement,
    "location_code_strategy": LocationCodeStrategy,
}

_LOCATION_REF_FIELDS = frozenset({
    "default_receiving_location",
    "default_dispatch_location",
    "default_returns_location",
    "default_quarantine_location",
})

_JSON_FIELDS = frozenset({
    "operating_hours",
    "custom_labels",
    "custom_units",
    "custom_priorities",
    "custom_settings",
})

_STRING_FIELDS = frozenset({
    "barcode_prefix",
    "label_template",
})

_EDITABLE_FIELDS = _BOOLEAN_FIELDS | set(_ENUM_FIELDS) | _LOCATION_REF_FIELDS | _JSON_FIELDS | _STRING_FIELDS


class SettingsUpdateService:
    @staticmethod
    def _assert_editable(data):
        unknown = set(data.keys()) - _EDITABLE_FIELDS
        if unknown:
            raise DomainError("Unknown or non-editable warehouse settings fields.", details={"fields": sorted(unknown)})
        forbidden = set(data.keys()) & set(WAREHOUSE_IMMUTABLE_SETTINGS)
        if forbidden:
            raise DomainError("Immutable warehouse settings cannot be modified.", details={"fields": sorted(forbidden)})

    @staticmethod
    def _validate_enum(field, value):
        choices = _ENUM_FIELDS[field]
        if value not in choices.values:
            raise DomainError("Invalid value for warehouse setting.", details={"field": field, "value": str(value)})

    @staticmethod
    def _resolve_location(settings, value):
        if value is None:
            return None
        if not isinstance(value, Location):
            raise DomainError("Location reference must be a Location instance.", details={"provided_type": type(value).__name__})
        if value.warehouse_id != settings.warehouse_id:
            raise DomainError("Location does not belong to this warehouse.", details={"location_id": str(value.pk), "warehouse_id": str(settings.warehouse_id)})
        if value.is_deleted:
            raise LocationNotFoundError(details={"location_id": str(value.pk), "reason": "deleted"})
        return value

    @staticmethod
    @transaction.atomic
    def update(actor, *, settings, data, request=None):
        WarehouseAssertions.assert_policy(actor, "warehouse.settings.manage")
        WarehouseAssertions.assert_settings_in_tenant(actor, settings)
        SettingsUpdateService._assert_editable(data)
        locked = WarehouseSettings.objects.select_for_update().for_tenant(settings.tenant).filter(pk=settings.pk).first()
        if locked is None:
            raise SettingsNotFoundError(details={"settings_id": str(settings.pk)})
        before = {}
        update_fields = []
        for field in _BOOLEAN_FIELDS:
            if field in data:
                value = bool(data[field])
                if getattr(locked, field) != value:
                    before[field] = getattr(locked, field)
                    setattr(locked, field, value)
                    update_fields.append(field)
        for field, enum_cls in _ENUM_FIELDS.items():
            if field in data:
                value = data[field]
                SettingsUpdateService._validate_enum(field, value)
                if getattr(locked, field) != value:
                    before[field] = getattr(locked, field)
                    setattr(locked, field, value)
                    update_fields.append(field)
        for field in _LOCATION_REF_FIELDS:
            if field in data:
                value = SettingsUpdateService._resolve_location(locked, data[field])
                current = getattr(locked, field)
                if current != value:
                    before[field + "_id"] = str(current.pk) if current is not None else None
                    setattr(locked, field, value)
                    update_fields.append(field)
        for field in _STRING_FIELDS:
            if field in data:
                value = data[field] or ""
                if getattr(locked, field) != value:
                    before[field] = getattr(locked, field)
                    setattr(locked, field, value)
                    update_fields.append(field)
        for field in _JSON_FIELDS:
            if field in data:
                value = data[field] or {}
                if not isinstance(value, dict):
                    raise DomainError("Warehouse settings JSON field must be a dictionary.", details={"field": field, "provided_type": type(value).__name__})
                if field == "custom_settings":
                    validate_settings_custom_keys(value)
                if getattr(locked, field) != value:
                    before[field] = getattr(locked, field)
                    setattr(locked, field, value)
                    update_fields.append(field)
        if not update_fields:
            return locked
        locked.updated_by = actor.user
        update_fields.extend(["updated_by", "updated_at"])
        try:
            locked.save(update_fields=update_fields)
        except IntegrityError:
            raise ConcurrencyError("Warehouse settings update failed due to a concurrent write.")
        WarehouseAudit.record_settings(settings=locked, actor=actor.user, tenant=locked.tenant, event_code="warehouse.settings_updated", before=before, request=request)
        return locked

    @staticmethod
    @transaction.atomic
    def set_boolean(actor, *, settings, field, value, request=None):
        return SettingsUpdateService.update(actor, settings=settings, data={field: value}, request=request)

    @staticmethod
    @transaction.atomic
    def set_enum(actor, *, settings, field, value, request=None):
        return SettingsUpdateService.update(actor, settings=settings, data={field: value}, request=request)

    @staticmethod
    @transaction.atomic
    def set_default_location(actor, *, settings, role, location, request=None):
        field = f"default_{role}_location"
        if field not in _LOCATION_REF_FIELDS:
            raise DomainError("Unknown default location role.", details={"role": role, "allowed": sorted(_LOCATION_REF_FIELDS)})
        return SettingsUpdateService.update(actor, settings=settings, data={field: location}, request=request)

    @staticmethod
    @transaction.atomic
    def set_custom_map(actor, *, settings, field, mapping, request=None):
        if field not in _JSON_FIELDS:
            raise DomainError("Unknown warehouse settings map field.", details={"field": field, "allowed": sorted(_JSON_FIELDS)})
        if not isinstance(mapping, dict):
            raise DomainError("Map must be a dictionary.", details={"field": field, "provided_type": type(mapping).__name__})
        return SettingsUpdateService.update(actor, settings=settings, data={field: mapping}, request=request)