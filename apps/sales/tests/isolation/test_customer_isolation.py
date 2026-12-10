# apps/sales/tests/isolation/test_customer_isolation.py

import pytest

from apps.sales.models import Customer
from apps.sales.selectors.customer import CustomerSelector


@pytest.mark.django_db
def test_customers_isolated_by_tenant(tenant_a, tenant_b, customer_a, customer_b):
    a_ids = set(Customer.objects.for_tenant(tenant_a).values_list("pk", flat=True))
    b_ids = set(Customer.objects.for_tenant(tenant_b).values_list("pk", flat=True))
    assert customer_a.pk in a_ids
    assert customer_a.pk not in b_ids
    assert customer_b.pk in b_ids
    assert customer_b.pk not in a_ids


@pytest.mark.django_db
def test_selector_rejects_cross_tenant_customer(actor_a, customer_b):
    from apps.sales.exceptions import CustomerNotFound
    with pytest.raises(CustomerNotFound):
        CustomerSelector.get_customer(actor=actor_a, customer_id=customer_b.pk)


@pytest.mark.django_db
def test_selector_by_number_rejects_cross_tenant(actor_a, customer_b):
    from apps.sales.exceptions import CustomerNotFound
    with pytest.raises(CustomerNotFound):
        CustomerSelector.get_customer_by_number(actor=actor_a, customer_number=customer_b.customer_number)


@pytest.mark.django_db
def test_selector_list_scoped(actor_a, customer_a, customer_b):
    qs = CustomerSelector.list_customers(actor=actor_a, filters={})
    ids = set(qs.values_list("pk", flat=True))
    assert customer_a.pk in ids
    assert customer_b.pk not in ids


@pytest.mark.django_db
def test_customer_number_shared_across_tenants(tenant_a, tenant_b):
    from apps.sales.tests.factories.customer import CustomerFactory
    a = CustomerFactory(tenant=tenant_a, customer_number="CU-SHARED-1")
    b = CustomerFactory(tenant=tenant_b, customer_number="CU-SHARED-1")
    assert a.pk != b.pk