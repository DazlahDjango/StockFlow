import pytest
from apps.accounts.exceptions import PermissionDeniedError
from apps.procurement.constants import ApprovalTargetType
from apps.procurement.exceptions import (
    ApprovalNotFoundError,
    GoodsReceiptNotFoundError,
    PurchaseOrderNotFoundError,
    PurchaseRequestNotFoundError,
    SequenceNotFoundError,
    SupplierReferenceNotFoundError,
)
from apps.procurement.models import Approval, GoodsReceipt, PurchaseOrder, PurchaseRequest, Sequence, SupplierOrderReference
from apps.procurement.services.approval import request_approval
from apps.procurement.services.goods_receipt import get_goods_receipt, list_goods_receipts
from apps.procurement.services.purchase_order import get_purchase_order, list_purchase_orders
from apps.procurement.services.purchase_request import get_purchase_request, list_purchase_requests


pytestmark = pytest.mark.django_db


def test_purchase_request_get_rejects_cross_tenant(actor, other_tenant, purchase_request):
    with pytest.raises((PurchaseRequestNotFoundError, PermissionDeniedError)):
        get_purchase_request(actor=actor, tenant=other_tenant, request_id=purchase_request.pk)


def test_purchase_request_list_scoped(actor, tenant, other_tenant, purchase_request):
    qs = list_purchase_requests(actor=actor, tenant=tenant)
    assert qs.filter(pk=purchase_request.pk).exists()
    with pytest.raises(PermissionDeniedError):
        list_purchase_requests(actor=actor, tenant=other_tenant)


def test_purchase_order_get_rejects_cross_tenant(actor, other_tenant, purchase_order):
    with pytest.raises((PurchaseOrderNotFoundError, PermissionDeniedError)):
        get_purchase_order(actor=actor, tenant=other_tenant, order_id=purchase_order.pk)


def test_purchase_order_list_scoped(actor, tenant, other_tenant, purchase_order):
    qs = list_purchase_orders(actor=actor, tenant=tenant)
    assert qs.filter(pk=purchase_order.pk).exists()
    with pytest.raises(PermissionDeniedError):
        list_purchase_orders(actor=actor, tenant=other_tenant)


def test_goods_receipt_get_rejects_cross_tenant(actor, other_tenant, goods_receipt):
    with pytest.raises((GoodsReceiptNotFoundError, PermissionDeniedError)):
        get_goods_receipt(actor=actor, tenant=other_tenant, receipt_id=goods_receipt.pk)


def test_goods_receipt_list_scoped(actor, tenant, other_tenant, goods_receipt):
    qs = list_goods_receipts(actor=actor, tenant=tenant)
    assert qs.filter(pk=goods_receipt.pk).exists()
    with pytest.raises(PermissionDeniedError):
        list_goods_receipts(actor=actor, tenant=other_tenant)


def test_approval_manager_scoped_by_tenant(actor, tenant, other_tenant, purchase_order):
    approval = request_approval(actor=actor, tenant=tenant, target_type=ApprovalTargetType.PURCHASE_ORDER, target_id=purchase_order.pk)
    assert Approval.objects.for_tenant(tenant).filter(pk=approval.pk).exists()
    assert not Approval.objects.for_tenant(other_tenant).filter(pk=approval.pk).exists()


def test_sequence_manager_scoped_by_tenant(actor, tenant, other_tenant, purchase_order):
    from apps.procurement.services.sequence import issue_sequence_number
    from apps.procurement.constants import SequenceScope
    issue_sequence_number(tenant=tenant, scope=SequenceScope.PURCHASE_ORDER, actor=actor)
    assert Sequence.objects.for_tenant(tenant).count() == 1
    assert Sequence.objects.for_tenant(other_tenant).count() == 0


def test_sequence_peek_isolated(actor, tenant, other_tenant):
    from apps.procurement.services.sequence import issue_sequence_number, peek_sequence_number
    from apps.procurement.constants import SequenceScope
    issue_sequence_number(tenant=tenant, scope=SequenceScope.PURCHASE_ORDER, actor=actor)
    issue_sequence_number(tenant=tenant, scope=SequenceScope.PURCHASE_ORDER, actor=actor)
    assert peek_sequence_number(tenant=tenant, scope=SequenceScope.PURCHASE_ORDER) == "PO-000003"
    assert peek_sequence_number(tenant=other_tenant, scope=SequenceScope.PURCHASE_ORDER) == "PO-000001"


def test_supplier_order_reference_isolation(actor, tenant, other_tenant, purchase_order):
    from apps.procurement.tests.factories import SupplierOrderReferenceFactory
    ref = SupplierOrderReferenceFactory(tenant=tenant, purchase_order=purchase_order)
    assert SupplierOrderReference.objects.for_tenant(tenant).filter(pk=ref.pk).exists()
    assert not SupplierOrderReference.objects.for_tenant(other_tenant).filter(pk=ref.pk).exists()