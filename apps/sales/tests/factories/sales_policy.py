# apps/sales/tests/factories/sales_policy.py

import factory
from factory.django import DjangoModelFactory

from apps.sales.constants import SalesConfigKey
from apps.sales.models import SalesPolicy
from apps.tenants.models import Tenant


class SalesPolicyFactory(DjangoModelFactory):
    class Meta:
        model = SalesPolicy

    tenant = factory.SubFactory("apps.sales.tests.factories.sales_policy.TenantFactory")
    key = SalesConfigKey.ALLOW_BACKORDER
    value = factory.LazyFunction(lambda: {"value": False})
    group = "general"
    description = ""
    is_enabled = True
    is_required = False
    is_overridable = True


class ReservationPolicyFactory(SalesPolicyFactory):
    key = SalesConfigKey.RESERVATION_POLICY
    value = factory.LazyFunction(lambda: {"value": "on_confirm"})


class ApprovalPolicyFactory(SalesPolicyFactory):
    key = SalesConfigKey.APPROVAL_REQUIRED
    value = factory.LazyFunction(lambda: {"value": False})


class TenantFactory(DjangoModelFactory):
    class Meta:
        model = Tenant

    slug = factory.Sequence(lambda n: f"sales-tenant-{n}")
    name = factory.Sequence(lambda n: f"Sales Tenant {n}")
    status = "active"
    country = "KE"
    currency = "KES"
    timezone = "Africa/Nairobi"