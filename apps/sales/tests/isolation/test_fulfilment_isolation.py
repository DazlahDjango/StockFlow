# apps/sales/tests/isolation/test_fulfilment_isolation.py

import pytest

from apps.sales.models import Fulfilment
from apps.sales.selectors.fulfilment import FulfilmentSelector


@pytest.mark.django_db
def test_fulfilments_isolated_by_tenant(tenant_a, tenant_b, fulfilment_a, fulfilment_b):
    a_ids = set(Fulfilment.objects.for_tenant(tenant_a).values_list("pk", flat=True))
    b_ids = set(Fulfilment.objects.for_tenant(tenant_b).values_list("pk", flat=True))
    assert fulfilment_a.pk in a_ids
    assert fulfilment_a.pk not in b_ids
    assert fulfilment_b.pk in b_ids
    assert fulfilment_b.pk not in a_ids


@pytest.mark.django_db
def test_selector_rejects_cross_tenant_fulfilment(actor_a, fulfilment_b):
    from apps.sales.exceptions import FulfilmentNotFound
    with pytest.raises(FulfilmentNotFound):
        FulfilmentSelector.get_fulfilment(actor=actor_a, fulfilment_id=fulfilment_b.pk)


@pytest.mark.django_db
def test_selector_list_scoped(actor_a, fulfilment_a, fulfilment_b):
    qs = FulfilmentSelector.list_fulfilments(actor=actor_a, filters={})
    ids = set(qs.values_list("pk", flat=True))
    assert fulfilment_a.pk in ids
    assert fulfilment_b.pk not in ids