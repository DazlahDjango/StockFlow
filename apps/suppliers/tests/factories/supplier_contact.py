# apps/suppliers/tests/factories/supplier_contact.py

import factory
from factory.django import DjangoModelFactory

from apps.suppliers.constants import SupplierContactRole
from apps.suppliers.models import SupplierContact
from apps.suppliers.tests.factories.supplier import SupplierFactory
from apps.suppliers.tests.factories.user import UserFactory

__all__ = ["SupplierContactFactory"]


class SupplierContactFactory(DjangoModelFactory):
    class Meta:
        model = SupplierContact

    tenant = factory.LazyAttribute(lambda o: o.supplier.tenant)
    supplier = factory.SubFactory(SupplierFactory)
    name = factory.Sequence(lambda n: f"Contact {n}")
    title = ""
    department = ""
    role = SupplierContactRole.SALES
    email = factory.Sequence(lambda n: f"contact{n}@vendor.local")
    phone = ""
    mobile = ""
    notes = ""
    is_primary = False
    receives_notifications = False
    metadata = factory.LazyFunction(dict)
    created_by = factory.SubFactory(UserFactory)
    updated_by = factory.LazyAttribute(lambda o: o.created_by)