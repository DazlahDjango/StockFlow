# apps/suppliers/tests/factories/supplier_note.py

import factory
from factory.django import DjangoModelFactory

from apps.suppliers.constants import SupplierNoteVisibility
from apps.suppliers.models import SupplierNote
from apps.suppliers.tests.factories.supplier import SupplierFactory
from apps.suppliers.tests.factories.user import UserFactory

__all__ = ["SupplierNoteFactory"]


class SupplierNoteFactory(DjangoModelFactory):
    class Meta:
        model = SupplierNote

    tenant = factory.LazyAttribute(lambda o: o.supplier.tenant)
    supplier = factory.SubFactory(SupplierFactory)
    title = factory.Sequence(lambda n: f"Note {n}")
    body = factory.Faker("paragraph")
    visibility = SupplierNoteVisibility.INTERNAL
    is_pinned = False
    metadata = factory.LazyFunction(dict)
    created_by = factory.SubFactory(UserFactory)
    updated_by = factory.LazyAttribute(lambda o: o.created_by)