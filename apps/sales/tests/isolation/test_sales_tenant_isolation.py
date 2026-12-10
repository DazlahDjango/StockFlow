# apps/sales/tests/isolation/test_sales_tenant_isolation.py

import pytest

from apps.sales.models import SalesOrder
from apps.sales.selectors.sales_order import SalesOrderSelector


@pytest.mark.django_db
def test_orders_for_tenant_a_do_not_leak_into_b(tenant_a, tenant_b, order_a, order_b):
    a_ids = set(SalesOrder.objects.for_tenant(tenant_a).values_list("pk", flat=True))
    b_ids = set(SalesOrder.objects.for_tenant(tenant_b).values_list("pk", flat=True))
    assert order_a.pk in a_ids
    assert order_a.pk not in b_ids
    assert order_b.pk in b_ids
    assert order_b.pk not in a_ids


@pytest.mark.django_db
def test_for_tenant_none_returns_empty(order_a):
    assert SalesOrder.objects.for_tenant(None).count() == 0


@pytest.mark.django_db
def test_selector_scopes_to_actor_tenant(actor_a, order_a, order_b):
    qs = SalesOrderSelector.list_orders(actor=actor_a, filters={})
    ids = set(qs.values_list("pk", flat=True))
    assert order_a.pk in ids
    assert order_b.pk not in ids


@pytest.mark.django_db
def test_selector_get_order_rejects_cross_tenant(actor_a, order_b):
    from apps.sales.exceptions import OrderNotFound
    with pytest.raises(OrderNotFound):
        SalesOrderSelector.get_order(actor=actor_a, order_id=order_b.pk)


@pytest.mark.django_db
def test_selector_by_number_rejects_cross_tenant(actor_a, order_b):
    from apps.sales.exceptions import OrderNotFound
    with pytest.raises(OrderNotFound):
        SalesOrderSelector.get_order_by_number(actor=actor_a, order_number=order_b.order_number)


@pytest.mark.django_db
def test_soft_deleted_order_not_visible_to_tenant(tenant_a, order_a):
    order_a.soft_delete()
    assert not SalesOrder.objects.for_tenant(tenant_a).filter(pk=order_a.pk).exists()
    assert SalesOrder.all_objects.for_tenant(tenant_a).filter(pk=order_a.pk).exists()