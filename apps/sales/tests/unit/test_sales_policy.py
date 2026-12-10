# apps/sales/tests/unit/test_sales_policy.py

import pytest

from apps.sales.constants import SalesConfigKey
from apps.sales.models import SalesPolicy
from apps.sales.tests.factories.sales_policy import (
    ApprovalPolicyFactory,
    ReservationPolicyFactory,
    SalesPolicyFactory,
)


@pytest.mark.django_db
def test_policy_created_enabled_by_default(sales_tenant):
    policy = SalesPolicyFactory(tenant=sales_tenant)
    assert policy.pk is not None
    assert policy.is_enabled is True


@pytest.mark.django_db
def test_policy_key_unique_per_tenant(sales_tenant):
    from django.db import IntegrityError
    SalesPolicyFactory(tenant=sales_tenant, key=SalesConfigKey.ALLOW_BACKORDER)
    with pytest.raises(IntegrityError):
        SalesPolicyFactory(tenant=sales_tenant, key=SalesConfigKey.ALLOW_BACKORDER)


@pytest.mark.django_db
def test_policy_key_can_repeat_across_tenants(sales_tenant, other_sales_tenant):
    a = SalesPolicyFactory(tenant=sales_tenant, key=SalesConfigKey.ALLOW_BACKORDER)
    b = SalesPolicyFactory(tenant=other_sales_tenant, key=SalesConfigKey.ALLOW_BACKORDER)
    assert a.pk != b.pk


@pytest.mark.django_db
def test_enabled_scope(sales_tenant):
    on = SalesPolicyFactory(tenant=sales_tenant, is_enabled=True)
    off = SalesPolicyFactory(tenant=sales_tenant, key=SalesConfigKey.ALLOW_NEGATIVE_STOCK, is_enabled=False)
    qs = SalesPolicy.objects.for_tenant(sales_tenant).enabled()
    ids = set(qs.values_list("pk", flat=True))
    assert on.pk in ids
    assert off.pk not in ids


@pytest.mark.django_db
def test_required_scope(sales_tenant):
    required = SalesPolicyFactory(tenant=sales_tenant, key=SalesConfigKey.RESERVATION_POLICY, is_required=True)
    optional = SalesPolicyFactory(tenant=sales_tenant, key=SalesConfigKey.ALLOW_BACKORDER, is_required=False)
    qs = SalesPolicy.objects.for_tenant(sales_tenant).required()
    ids = set(qs.values_list("pk", flat=True))
    assert required.pk in ids
    assert optional.pk not in ids


@pytest.mark.django_db
def test_by_key(sales_tenant):
    target = ReservationPolicyFactory(tenant=sales_tenant)
    qs = SalesPolicy.objects.for_tenant(sales_tenant).by_key(SalesConfigKey.RESERVATION_POLICY)
    assert target.pk in set(qs.values_list("pk", flat=True))


@pytest.mark.django_db
def test_by_keys(sales_tenant):
    a = ReservationPolicyFactory(tenant=sales_tenant)
    b = ApprovalPolicyFactory(tenant=sales_tenant)
    qs = SalesPolicy.objects.for_tenant(sales_tenant).by_keys([SalesConfigKey.RESERVATION_POLICY, SalesConfigKey.APPROVAL_REQUIRED])
    assert set(qs.values_list("pk", flat=True)) == {a.pk, b.pk}


@pytest.mark.django_db
def test_reservation_policy_value_roundtrip(sales_tenant):
    policy = ReservationPolicyFactory(tenant=sales_tenant, value={"value": "on_confirm"})
    assert policy.value == {"value": "on_confirm"}


@pytest.mark.django_db
def test_for_tenant_scopes_correctly(sales_tenant, other_sales_tenant):
    mine = SalesPolicyFactory(tenant=sales_tenant)
    other = SalesPolicyFactory(tenant=other_sales_tenant)
    ids = set(SalesPolicy.objects.for_tenant(sales_tenant).values_list("pk", flat=True))
    assert mine.pk in ids
    assert other.pk not in ids


@pytest.mark.django_db
def test_overridable_scope(sales_tenant):
    overridable = SalesPolicyFactory(tenant=sales_tenant, key=SalesConfigKey.RESERVATION_POLICY, is_overridable=True)
    locked = SalesPolicyFactory(tenant=sales_tenant, key=SalesConfigKey.ALLOW_BACKORDER, is_overridable=False)
    qs = SalesPolicy.objects.for_tenant(sales_tenant).overridable()
    ids = set(qs.values_list("pk", flat=True))
    assert overridable.pk in ids
    assert locked.pk not in ids