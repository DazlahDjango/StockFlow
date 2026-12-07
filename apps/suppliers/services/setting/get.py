# apps/suppliers/services/setting/get.py

from apps.suppliers.constants import SUPPLIER_DEFAULT_SETTINGS, SupplierSettingKey
from apps.suppliers.models import SupplierSetting
from apps.suppliers.services.permissions import assert_can_manage_settings
from apps.suppliers.services.setting.validate import validate_setting_key

__all__ = [
    "get_all_settings",
    "get_setting",
    "get_settings_map",
    "setting_enabled",
]


def get_setting(*, context, key, default=None):
    assert_can_manage_settings(context)
    validate_setting_key(key)
    value = SupplierSetting.objects.get_value(context.tenant, key, default=default)
    return {"key": key, "value": value, "is_default": value == SUPPLIER_DEFAULT_SETTINGS.get(key)}


def get_settings_map(*, context, keys=None):
    assert_can_manage_settings(context)
    if keys is None:
        keys = list(SupplierSettingKey.values)
    for key in keys:
        validate_setting_key(key)
    return SupplierSetting.objects.get_many(context.tenant, keys)


def get_all_settings(*, context):
    assert_can_manage_settings(context)
    qs = SupplierSetting.objects.for_tenant(context.tenant).active().ordered()
    return list(qs)


def setting_enabled(*, context, key):
    assert_can_manage_settings(context)
    validate_setting_key(key)
    setting = SupplierSetting.objects.for_tenant(context.tenant).active().for_key(key).first()
    return bool(setting and setting.is_enabled)