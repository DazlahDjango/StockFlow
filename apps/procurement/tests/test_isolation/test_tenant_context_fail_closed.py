import pytest

from apps.common.exceptions import TenantContextMissing
from apps.procurement.models import Approval, GoodsReceipt, PurchaseOrder, PurchaseOrderLine, PurchaseRequest, PurchaseRequestLine, Sequence, SupplierOrderReference


pytestmark = pytest.mark.django_db


def test_purchase_request_for_tenant_none_fails_closed():
    with pytest.raises(TenantContextMissing):
        PurchaseRequest.objects.for_tenant(None)


def test_purchase_order_for_tenant_none_fails_closed():
    with pytest.raises(TenantContextMissing):
        PurchaseOrder.objects.for_tenant(None)


def test_purchase_order_line_for_tenant_none_fails_closed():
    with pytest.raises(TenantContextMissing):
        PurchaseOrderLine.objects.for_tenant(None)


def test_purchase_request_line_for_tenant_none_fails_closed():
    with pytest.raises(TenantContextMissing):
        PurchaseRequestLine.objects.for_tenant(None)


def test_goods_receipt_for_tenant_none_fails_closed():
    with pytest.raises(TenantContextMissing):
        GoodsReceipt.objects.for_tenant(None)


def test_approval_for_tenant_none_fails_closed():
    with pytest.raises(TenantContextMissing):
        Approval.objects.for_tenant(None)


def test_sequence_for_tenant_none_fails_closed():
    with pytest.raises(TenantContextMissing):
        Sequence.objects.for_tenant(None)


def test_supplier_order_reference_for_tenant_none_fails_closed():
    with pytest.raises(TenantContextMissing):
        SupplierOrderReference.objects.for_tenant(None)


def test_purchase_request_default_manager_hides_deleted(tenant, owner_user):
    pr = PurchaseRequest.objects.create(
        tenant=tenant,
        reference="PR-SOFT-0001",
        title="Soft Delete Test",
        created_by=owner_user,
        updated_by=owner_user,
    )
    pr.soft_delete(by=owner_user)
    assert PurchaseRequest.objects.filter(pk=pr.pk).exists() is False
    assert PurchaseRequest.all_objects.filter(pk=pr.pk).exists() is True


def test_purchase_order_default_manager_hides_deleted(tenant, supplier):
    po = PurchaseOrder.objects.create(tenant=tenant, reference="PO-SOFT-0001", supplier=supplier)
    po.soft_delete()
    assert PurchaseOrder.objects.filter(pk=po.pk).exists() is False
    assert PurchaseOrder.all_objects.filter(pk=po.pk).exists() is True


def test_sequence_default_manager_hides_deleted(tenant):
    seq = Sequence.objects.create(tenant=tenant, scope="purchase_order", name="delete-test", prefix="PO")
    seq.soft_delete()
    assert Sequence.objects.filter(pk=seq.pk).exists() is False
    assert Sequence.all_objects.filter(pk=seq.pk).exists() is True


def test_tenant_isolation_after_deletion(tenant, other_tenant, purchase_request):
    purchase_request.soft_delete()
    assert PurchaseRequest.objects.for_tenant(tenant).count() == 0
    assert PurchaseRequest.objects.for_tenant(other_tenant).count() == 0