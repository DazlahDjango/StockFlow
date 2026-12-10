# apps/suppliers/tests/factories/supplier_quota.py

import factory
from factory.django import DjangoModelFactory

from apps.suppliers.constants import SUPPLIER_DEFAULT_QUOTAS, SupplierQuotaKey
from apps.suppliers.models import SupplierQuota
from apps.suppliers.tests.factories.tenant import TenantFactory
from apps.suppliers.tests.factories.user import UserFactory

__all__ = ["SupplierQuotaFactory"]


class SupplierQuotaFactory(DjangoModelFactory):
    class Meta:
        model = SupplierQuota

    tenant = factory.SubFactory(TenantFactory)
    key = SupplierQuotaKey.MAX_SUPPLIERS
    limit = factory.LazyAttribute(lambda o: SUPPLIER_DEFAULT_QUOTAS.get(o.key) or 0)
    used = 0
    description = ""
    created_by = factory.SubFactory(UserFactory)
    updated_by = factory.LazyAttribute(lambda o: o.created_by)