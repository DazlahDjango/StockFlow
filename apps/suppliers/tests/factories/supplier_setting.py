# apps/suppliers/tests/factories/supplier_setting.py

import factory
from factory.django import DjangoModelFactory

from apps.suppliers.constants import SUPPLIER_DEFAULT_SETTINGS, SupplierSettingKey
from apps.suppliers.models import SupplierSetting
from apps.suppliers.tests.factories.tenant import TenantFactory
from apps.suppliers.tests.factories.user import UserFactory

__all__ = ["SupplierSettingFactory"]


class SupplierSettingFactory(DjangoModelFactory):
    class Meta:
        model = SupplierSetting

    tenant = factory.SubFactory(TenantFactory)
    key = SupplierSettingKey.REQUIRE_CODE
    value = factory.LazyAttribute(lambda o: SUPPLIER_DEFAULT_SETTINGS.get(o.key))
    is_enabled = True
    description = ""
    created_by = factory.SubFactory(UserFactory)
    updated_by = factory.LazyAttribute(lambda o: o.created_by)