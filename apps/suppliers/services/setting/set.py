# apps/suppliers/services/setting/set.py

from django.db import transaction

from apps.suppliers.constants import SUPPLIER_DEFAULT_SETTINGS, SupplierSettingKey
from apps.suppliers.exceptions import SupplierSettingNotFoundError
from apps.suppliers.models import SupplierSetting
from apps.suppliers.services.permissions import assert_can_manage_settings
from apps.suppliers.services.setting.validate import validate_setting_key, validate_setting_value

__all__ = [
    "ensure_default_settings",
    "reset_setting",
    "reset_settings",
    "set_setting",
    "set_settings",
]


@transaction.atomic
def set_setting(*, context, key, value, is_enabled=True, request=None, metadata=None):
    assert_can_manage_settings(context)
    validate_setting_key(key)
    value = validate_setting_value(key=key, value=value)
    setting = SupplierSetting.objects.set_value(
        context.tenant,
        key,
        value,
        actor=getattr(context.actor, "user", None),
        is_enabled=bool(is_enabled),
    )
    from apps.suppliers.services.audit.supplier_audit import SupplierAudit
    from apps.suppliers.constants import SupplierAuditAction
    SupplierAudit.record_setting(
        setting=setting,
        actor=getattr(context.actor, "user", None),
        tenant=context.tenant,
        event_code=SupplierAuditAction.UPDATED,
        metadata={**(metadata or {}), "key": key, "value": value, "is_enabled": bool(is_enabled)},
        request=request or context.request,
    )
    return setting


@transaction.atomic
def set_settings(*, context, entries, request=None, metadata=None):
    assert_can_manage_settings(context)
    results = []
    for entry in entries or []:
        key = entry.get("key")
        value = entry.get("value")
        is_enabled = entry.get("is_enabled", True)
        if not key:
            raise SupplierSettingNotFoundError(details={"reason": "key_required"})
        results.append(set_setting(context=context, key=key, value=value, is_enabled=is_enabled, request=request, metadata=metadata))
    return results


@transaction.atomic
def reset_setting(*, context, key, request=None, metadata=None):
    assert_can_manage_settings(context)
    validate_setting_key(key)
    default = SUPPLIER_DEFAULT_SETTINGS.get(key)
    return set_setting(context=context, key=key, value=default, is_enabled=True, request=request, metadata={**(metadata or {}), "reset": True})


@transaction.atomic
def reset_settings(*, context, keys=None, request=None, metadata=None):
    assert_can_manage_settings(context)
    if keys is None:
        keys = list(SupplierSettingKey.values)
    results = []
    for key in keys:
        results.append(reset_setting(context=context, key=key, request=request, metadata=metadata))
    return results


@transaction.atomic
def ensure_default_settings(*, context, request=None, metadata=None):
    assert_can_manage_settings(context)
    created = SupplierSetting.objects.ensure_defaults(context.tenant, actor=getattr(context.actor, "user", None))
    if created:
        from apps.suppliers.services.audit.supplier_audit import SupplierAudit
        from apps.suppliers.constants import SupplierAuditAction
        for setting in created:
            SupplierAudit.record_setting(
                setting=setting,
                actor=getattr(context.actor, "user", None),
                tenant=context.tenant,
                event_code=SupplierAuditAction.CREATED,
                metadata={**(metadata or {}), "initialised": True},
                request=request or context.request,
            )
    return created