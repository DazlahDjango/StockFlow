# apps/sales/tests/isolation/test_dispatch_isolation.py

import pytest

from apps.sales.models import Dispatch
from apps.sales.selectors.dispatch import DispatchSelector


@pytest.mark.django_db
def test_dispatches_isolated_by_tenant(tenant_a, tenant_b, dispatch_a, dispatch_b):
    a_ids = set(Dispatch.objects.for_tenant(tenant_a).values_list("pk", flat=True))
    b_ids = set(Dispatch.objects.for_tenant(tenant_b).values_list("pk", flat=True))
    assert dispatch_a.pk in a_ids
    assert dispatch_a.pk not in b_ids
    assert dispatch_b.pk in b_ids
    assert dispatch_b.pk not in a_ids


@pytest.mark.django_db
def test_selector_rejects_cross_tenant_dispatch(actor_a, dispatch_b):
    from apps.sales.exceptions import DispatchNotFound
    with pytest.raises(DispatchNotFound):
        DispatchSelector.get_dispatch(actor=actor_a, dispatch_id=dispatch_b.pk)


@pytest.mark.django_db
def test_selector_list_scoped(actor_a, dispatch_a, dispatch_b):
    qs = DispatchSelector.list_dispatches(actor=actor_a, filters={})
    ids = set(qs.values_list("pk", flat=True))
    assert dispatch_a.pk in ids
    assert dispatch_b.pk not in ids