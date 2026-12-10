# apps/suppliers/tests/services/test_setting_services.py

import pytest

from apps.suppliers.constants import SUPPLIER_DEFAULT_SETTINGS, SupplierSettingKey
from apps.suppliers.exceptions import SupplierSettingNotFoundError, SupplierValidationError
from apps.suppliers.services.context import get_context
from apps.suppliers.services.setting import (
    ensure_default_settings,
    get_all_settings,
    get_setting,
    get_settings_map,
    reset_setting,
    reset_settings,
    set_setting,
    set_settings,
    setting_enabled,
)

__all__ = [
    "test_get_setting_returns_default_when_missing",
    "test_set_setting_persists",
    "test_set_setting_rejects_invalid_key",
    "test_set_setting_rejects_invalid_type",
    "test_set_settings_bulk",
    "test_reset_setting_restores_default",
    "test_reset_settings_all",
    "test_ensure_default_settings_creates_all",
    "test_get_settings_map_returns_defaults_and_overrides",
    "test_setting_enabled_reads_flag",
]


def _ctx(actor, tenant):
    return get_context(actor=actor, tenant=tenant)


def test_get_setting_returns_default_when_missing(actor, tenant):
    payload = get_setting(context=_ctx(actor, tenant), key=SupplierSettingKey.REQUIRE_CODE)
    assert payload["value"] == SUPPLIER_DEFAULT_SETTINGS[SupplierSettingKey.REQUIRE_CODE]
    assert payload["is_default"] is True


def test_set_setting_persists(actor, tenant):
    setting = set_setting(context=_ctx(actor, tenant), key=SupplierSettingKey.REQUIRE_TAX_ID, value=True)
    assert setting.value is True
    assert get_setting(context=_ctx(actor, tenant), key=SupplierSettingKey.REQUIRE_TAX_ID)["is_default"] is False


def test_set_setting_rejects_invalid_key(actor, tenant):
    with pytest.raises(SupplierSettingNotFoundError):
        set_setting(context=_ctx(actor, tenant), key="unknown.key", value=True)


def test_set_setting_rejects_invalid_type(actor, tenant):
    with pytest.raises(SupplierValidationError):
        set_setting(context=_ctx(actor, tenant), key=SupplierSettingKey.REQUIRE_CODE, value="not-a-bool")


def test_set_settings_bulk(actor, tenant):
    results = set_settings(
        context=_ctx(actor, tenant),
        entries=[
            {"key": SupplierSettingKey.REQUIRE_TAX_ID, "value": True},
            {"key": SupplierSettingKey.ALLOW_MULTIPLE_PRIMARY_CONTACTS, "value": True},
        ],
    )
    assert len(results) == 2


def test_reset_setting_restores_default(actor, tenant):
    set_setting(context=_ctx(actor, tenant), key=SupplierSettingKey.REQUIRE_TAX_ID, value=True)
    reset_setting(context=_ctx(actor, tenant), key=SupplierSettingKey.REQUIRE_TAX_ID)
    payload = get_setting(context=_ctx(actor, tenant), key=SupplierSettingKey.REQUIRE_TAX_ID)
    assert payload["is_default"] is True


def test_reset_settings_all(actor, tenant):
    results = reset_settings(context=_ctx(actor, tenant))
    assert len(results) == len(SupplierSettingKey.values)


def test_ensure_default_settings_creates_all(actor, tenant):
    ensure_default_settings(context=_ctx(actor, tenant))
    settings = get_all_settings(context=_ctx(actor, tenant))
    assert len(settings) == len(SupplierSettingKey.values)


def test_get_settings_map_returns_defaults_and_overrides(actor, tenant):
    set_setting(context=_ctx(actor, tenant), key=SupplierSettingKey.REQUIRE_TAX_ID, value=True)
    values = get_settings_map(context=_ctx(actor, tenant))
    assert values[SupplierSettingKey.REQUIRE_TAX_ID] is True
    assert values[SupplierSettingKey.REQUIRE_CODE] == SUPPLIER_DEFAULT_SETTINGS[SupplierSettingKey.REQUIRE_CODE]


def test_setting_enabled_reads_flag(actor, tenant):
    set_setting(context=_ctx(actor, tenant), key=SupplierSettingKey.REQUIRE_TAX_ID, value=True, is_enabled=False)
    assert setting_enabled(context=_ctx(actor, tenant), key=SupplierSettingKey.REQUIRE_TAX_ID) is False