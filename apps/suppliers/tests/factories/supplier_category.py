# apps/suppliers/tests/factories/supplier_category.py

import factory
from factory.django import DjangoModelFactory

from apps.suppliers.models import SupplierCategory
from apps.suppliers.tests.factories.tenant import TenantFactory
from apps.suppliers.tests.factories.user import UserFactory

__all__ = ["SupplierCategoryFactory"]


class SupplierCategoryFactory(DjangoModelFactory):
    class Meta:
        model = SupplierCategory

    tenant = factory.SubFactory(TenantFactory)
    name = factory.Sequence(lambda n: f"Category {n}")
    slug = factory.Sequence(lambda n: f"category-{n}")
    description = ""
    parent = None
    is_active = True
    sort_order = 0
    metadata = factory.LazyFunction(dict)
    created_by = factory.SubFactory(UserFactory)
    updated_by = factory.LazyAttribute(lambda o: o.created_by)