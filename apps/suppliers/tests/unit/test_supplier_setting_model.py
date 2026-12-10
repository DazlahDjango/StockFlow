# apps/suppliers/tests/unit/test_supplier_setting_model.py

from apps.suppliers.constants import SupplierSettingKey

__all__ = [
    "test_setting_defaults",
    "test_setting_unique_per_tenant",
]


def test_setting_defaults(supplier_setting):
    assert supplier_setting.key == SupplierSettingKey.REQUIRE_CODE
    assert supplier_setting.is_enabled is True


def test_setting_unique_per_tenant(supplier_setting):
    import pytest
    from django.db import IntegrityError
    from apps.suppliers.tests.factories import SupplierSettingFactory

    with pytest.raises(IntegrityError):
        SupplierSettingFactory(tenant=supplier_setting.tenant, key=supplier_setting.key)