# apps/suppliers/tests/factories/tenant.py

import factory
from factory.django import DjangoModelFactory

from apps.tenants.models import Tenant, TenantMembership
from apps.suppliers.tests.factories.user import UserFactory

__all__ = ["TenantFactory", "TenantMembershipFactory"]


class TenantFactory(DjangoModelFactory):
    class Meta:
        model = Tenant

    slug = factory.Sequence(lambda n: f"supplier-tenant-{n}")
    name = factory.Faker("company")
    owner = factory.SubFactory(UserFactory)
    status = "active"
    country = "KE"
    currency = "KES"
    timezone = "Africa/Nairobi"


class TenantMembershipFactory(DjangoModelFactory):
    class Meta:
        model = TenantMembership

    tenant = factory.SubFactory(TenantFactory)
    user = factory.SubFactory(UserFactory)
    role = "tenant_admin"
    status = "active"
    is_active = True