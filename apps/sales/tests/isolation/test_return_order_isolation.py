# apps/sales/tests/isolation/test_return_order_isolation.py

import pytest

from apps.sales.models import ReturnOrder
from apps.sales.selectors.return_order import ReturnOrderSelector


@pytest.mark.django_db
def test_returns_isolated_by_tenant(tenant_a, tenant_b, return_a, return_b):
    a_ids = set(ReturnOrder.objects.for_tenant(tenant_a).values_list("pk", flat=True))
    b_ids = set(ReturnOrder.objects.for_tenant(tenant_b).values_list("pk", flat=True))
    assert return_a.pk in a_ids
    assert return_a.pk not in b_ids
    assert return_b.pk in b_ids
    assert return_b.pk not in a_ids


@pytest.mark.django_db
def test_selector_rejects_cross_tenant_return(actor_a, return_b):
    from apps.sales.exceptions import ReturnNotFound
    with pytest.raises(ReturnNotFound):
        ReturnOrderSelector.get_return(actor=actor_a, return_id=return_b.pk)


@pytest.mark.django_db
def test_selector_list_scoped(actor_a, return_a, return_b):
    qs = ReturnOrderSelector.list_returns(actor=actor_a, filters={})
    ids = set(qs.values_list("pk", flat=True))
    assert return_a.pk in ids
    assert return_b.pk not in ids


@pytest.mark.django_db
def test_return_line_isolated_by_tenant(return_a, return_b):
    from apps.sales.models import ReturnOrderLine
    a_line_ids = set(ReturnOrderLine.objects.for_tenant(return_a.tenant).values_list("pk", flat=True))
    for line in return_b.lines.active():
        assert line.pk not in a_line_ids