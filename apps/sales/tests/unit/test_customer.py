# apps/sales/tests/unit/test_customer.py

import pytest

from apps.sales.constants import CustomerStatus, CustomerTier
from apps.sales.models import Customer
from apps.sales.tests.factories.customer import (
    BlacklistedCustomerFactory,
    CustomerFactory,
    SuspendedCustomerFactory,
)


@pytest.mark.django_db
def test_customer_created_with_defaults(sales_tenant):
    customer = CustomerFactory(tenant=sales_tenant)
    assert customer.pk is not None
    assert customer.status == CustomerStatus.ACTIVE
    assert customer.tier == CustomerTier.STANDARD
    assert customer.credit_used == 0


@pytest.mark.django_db
def test_customer_number_unique_per_tenant(sales_tenant):
    from django.db import IntegrityError
    CustomerFactory(tenant=sales_tenant, customer_number="CU-DUP-001")
    with pytest.raises(IntegrityError):
        CustomerFactory(tenant=sales_tenant, customer_number="CU-DUP-001")


@pytest.mark.django_db
def test_customer_number_can_repeat_across_tenants(sales_tenant, other_sales_tenant):
    a = CustomerFactory(tenant=sales_tenant, customer_number="CU-SHARED-001")
    b = CustomerFactory(tenant=other_sales_tenant, customer_number="CU-SHARED-001")
    assert a.pk != b.pk


@pytest.mark.django_db
def test_active_scope(sales_tenant):
    active = CustomerFactory(tenant=sales_tenant, status=CustomerStatus.ACTIVE)
    suspended = SuspendedCustomerFactory(tenant=sales_tenant)
    qs = Customer.objects.for_tenant(sales_tenant).active()
    ids = set(qs.values_list("pk", flat=True))
    assert active.pk in ids
    assert suspended.pk not in ids


@pytest.mark.django_db
def test_blacklisted_scope(sales_tenant):
    blacklisted = BlacklistedCustomerFactory(tenant=sales_tenant)
    qs = Customer.objects.for_tenant(sales_tenant).blacklisted()
    assert blacklisted.pk in set(qs.values_list("pk", flat=True))


@pytest.mark.django_db
def test_search_matches_name_email_and_number(sales_tenant):
    target = CustomerFactory(tenant=sales_tenant, name="Acme Corporation", email="acme@test.local", customer_number="CU-SEARCH-1")
    CustomerFactory(tenant=sales_tenant, name="Other Inc", email="other@test.local", customer_number="CU-SEARCH-2")
    qs = Customer.objects.for_tenant(sales_tenant).search("Acme")
    ids = set(qs.values_list("pk", flat=True))
    assert target.pk in ids
    assert len(ids) == 1


@pytest.mark.django_db
def test_by_email(sales_tenant):
    target = CustomerFactory(tenant=sales_tenant, email="findme@test.local")
    CustomerFactory(tenant=sales_tenant, email="other@test.local")
    qs = Customer.objects.for_tenant(sales_tenant).by_email("findme@test.local")
    assert set(qs.values_list("pk", flat=True)) == {target.pk}


@pytest.mark.django_db
def test_blacklisted_reason_persists(sales_tenant):
    customer = BlacklistedCustomerFactory(tenant=sales_tenant, blacklisted_reason="Stole product")
    assert customer.blacklisted_reason == "Stole product"


@pytest.mark.django_db
def test_for_tenant_scopes_correctly(sales_tenant, other_sales_tenant):
    mine = CustomerFactory(tenant=sales_tenant)
    other = CustomerFactory(tenant=other_sales_tenant)
    ids = set(Customer.objects.for_tenant(sales_tenant).values_list("pk", flat=True))
    assert mine.pk in ids
    assert other.pk not in ids


@pytest.mark.django_db
def test_ordered_by_name(sales_tenant):
    b = CustomerFactory(tenant=sales_tenant, name="Bravo")
    a = CustomerFactory(tenant=sales_tenant, name="Alpha")
    order = list(Customer.objects.for_tenant(sales_tenant).ordered_by_name().values_list("pk", flat=True))
    assert order.index(a.pk) < order.index(b.pk)