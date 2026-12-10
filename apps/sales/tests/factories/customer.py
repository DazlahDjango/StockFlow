# apps/sales/tests/factories/customer.py

import factory
from factory.django import DjangoModelFactory

from apps.sales.constants import (
    CustomerStatus,
    CustomerTier,
    CustomerType,
    PaymentTerms,
)
from apps.sales.models import Customer


class CustomerFactory(DjangoModelFactory):
    class Meta:
        model = Customer

    tenant = factory.SubFactory("apps.sales.tests.factories.sales_policy.TenantFactory")
    customer_number = factory.Sequence(lambda n: f"CU-{n:06d}")
    external_reference = ""
    name = factory.Sequence(lambda n: f"Customer {n}")
    company_name = ""
    customer_type = CustomerType.INDIVIDUAL
    tier = CustomerTier.STANDARD
    status = CustomerStatus.ACTIVE
    email = factory.Sequence(lambda n: f"customer{n}@test.local")
    phone = ""
    website = ""
    tax_identifier = ""
    registration_number = ""
    payment_terms = PaymentTerms.NET_30
    currency = "KES"
    credit_limit = 0
    credit_used = 0
    discount_percent = 0
    notes = ""
    tags = factory.LazyFunction(list)
    metadata = factory.LazyFunction(dict)


class BlacklistedCustomerFactory(CustomerFactory):
    status = CustomerStatus.BLACKLISTED
    blacklisted_reason = "Test blacklist"


class SuspendedCustomerFactory(CustomerFactory):
    status = CustomerStatus.SUSPENDED