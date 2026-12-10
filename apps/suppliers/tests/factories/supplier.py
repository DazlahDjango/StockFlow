# apps/suppliers/tests/factories/supplier.py

import factory
from factory.django import DjangoModelFactory

from apps.suppliers.constants import (
    SupplierPaymentTerm,
    SupplierRiskLevel,
    SupplierStatus,
    SupplierType,
)
from apps.suppliers.models import Supplier
from apps.suppliers.tests.factories.tenant import TenantFactory
from apps.suppliers.tests.factories.user import UserFactory

__all__ = ["SupplierFactory"]


class SupplierFactory(DjangoModelFactory):
    class Meta:
        model = Supplier

    tenant = factory.SubFactory(TenantFactory)
    name = factory.Sequence(lambda n: f"Supplier {n}")
    legal_name = factory.LazyAttribute(lambda o: f"{o.name} Ltd.")
    slug = factory.Sequence(lambda n: f"supplier-{n}")
    code = factory.Sequence(lambda n: f"SUP-{n:05d}")
    type = SupplierType.DISTRIBUTOR
    status = SupplierStatus.DRAFT
    risk_level = SupplierRiskLevel.LOW
    payment_term = SupplierPaymentTerm.NET_30
    email = factory.Sequence(lambda n: f"supplier{n}@vendor.local")
    phone = ""
    website = ""
    tax_id = ""
    vat_number = ""
    registration_number = ""
    currency = "KES"
    country = "KE"
    language = "en"
    timezone = "Africa/Nairobi"
    description = ""
    notes = ""
    tags = factory.LazyFunction(list)
    capabilities = factory.LazyFunction(list)
    custom_fields = factory.LazyFunction(dict)
    credit_limit = None
    lead_time_days = None
    is_preferred = False
    is_blocked_for_procurement = False
    blocked_reason = ""
    external_id = ""
    metadata = factory.LazyFunction(dict)
    created_by = factory.SubFactory(UserFactory)
    updated_by = factory.LazyAttribute(lambda o: o.created_by)