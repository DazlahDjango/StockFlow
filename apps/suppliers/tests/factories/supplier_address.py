# apps/suppliers/tests/factories/supplier_address.py

import factory
from factory.django import DjangoModelFactory

from apps.suppliers.constants import SupplierAddressType
from apps.suppliers.models import SupplierAddress
from apps.suppliers.tests.factories.supplier import SupplierFactory
from apps.suppliers.tests.factories.user import UserFactory

__all__ = ["SupplierAddressFactory"]


class SupplierAddressFactory(DjangoModelFactory):
    class Meta:
        model = SupplierAddress

    tenant = factory.LazyAttribute(lambda o: o.supplier.tenant)
    supplier = factory.SubFactory(SupplierFactory)
    address_type = SupplierAddressType.BILLING
    label = "Head Office"
    line1 = "1 Vendor Way"
    line2 = ""
    city = "Nairobi"
    state = "Nairobi County"
    postal_code = "00100"
    country = "KE"
    phone = ""
    is_default = False
    metadata = factory.LazyFunction(dict)
    created_by = factory.SubFactory(UserFactory)
    updated_by = factory.LazyAttribute(lambda o: o.created_by)