import pytest
from decimal import Decimal

from apps.accounts.exceptions import PermissionDeniedError
from apps.procurement.exceptions import ProcurementPermissionDenied
from apps.procurement.models import GoodsReceipt, GoodsReceiptLine, PurchaseOrderLine
from apps.procurement.services.goods_receipt import create_goods_receipt, post_goods_receipt, reverse_goods_receipt
from apps.procurement.services.purchase_order import approve_purchase_order, submit_purchase_order


pytestmark = pytest.mark.django_db


def _approved_order(purchase_order, actor):
    submit_purchase_order(actor=actor, purchase_order=purchase_order)
    return approve_purchase_order(actor=actor, purchase_order=purchase_order)


def _receipt_payload(purchase_order, quantity="5.0000"):
    line = purchase_order.lines.first()
    return {
        "purchase_order": purchase_order,
        "warehouse": purchase_order.destination_warehouse,
        "supplier": purchase_order.supplier,
        "lines": [
            {
                "purchase_order_line": line,
                "product": line.product,
                "product_sku": line.product_sku,
                "product_name": line.product_name,
                "unit_of_measure": line.unit_of_measure,
                "quantity": Decimal(quantity),
                "position": 1,
            }
        ],
    }


def test_post_receipt_rejects_cross_tenant(actor, tenant, other_tenant, purchase_order):
    _approved_order(purchase_order, actor)
    receipt = create_goods_receipt(actor=actor, tenant=tenant, data=_receipt_payload(purchase_order))
    receipt.tenant = other_tenant
    receipt.save(update_fields=["tenant"])
    with pytest.raises(Exception):
        post_goods_receipt(actor=actor, receipt=receipt)


def test_post_receipt_cross_tenant_order_line_blocked(actor, tenant, other_tenant, purchase_order, other_warehouse):
    _approved_order(purchase_order, actor)
    receipt = create_goods_receipt(actor=actor, tenant=tenant, data=_receipt_payload(purchase_order))
    line = receipt.lines.first()
    line.tenant = other_tenant
    line.save(update_fields=["tenant"])
    with pytest.raises((ProcurementPermissionDenied, PermissionDeniedError)):
        post_goods_receipt(actor=actor, receipt=receipt)
    receipt.refresh_from_db()
    assert receipt.status == "draft"
    purchase_order_line = purchase_order.lines.first()
    purchase_order_line.refresh_from_db()
    assert purchase_order_line.received_quantity == Decimal("0.0000")


def test_reverse_receipt_rejects_cross_tenant(actor, tenant, other_tenant, purchase_order):
    _approved_order(purchase_order, actor)
    receipt = create_goods_receipt(actor=actor, tenant=tenant, data=_receipt_payload(purchase_order))
    post_goods_receipt(actor=actor, receipt=receipt)
    receipt.tenant = other_tenant
    receipt.save(update_fields=["tenant"])
    with pytest.raises(Exception):
        reverse_goods_receipt(actor=actor, receipt=receipt, reason="cross")


def test_receipt_lines_isolation(tenant, other_tenant, purchase_order, actor):
    _approved_order(purchase_order, actor)
    receipt = create_goods_receipt(actor=actor, tenant=tenant, data=_receipt_payload(purchase_order))
    assert GoodsReceiptLine.objects.for_tenant(tenant).count() == 1
    assert GoodsReceiptLine.objects.for_tenant(other_tenant).count() == 0


def test_receipt_posting_does_not_leak_to_other_tenant_order_lines(actor, tenant, other_tenant, purchase_order, other_supplier, other_product, other_warehouse, other_user):
    _approved_order(purchase_order, actor)
    from apps.procurement.models import PurchaseOrder
    from apps.procurement.constants import PurchaseOrderStatus
    other_order = PurchaseOrder.objects.create(
        tenant=other_tenant,
        reference="PO-OTHER-0001",
        status=PurchaseOrderStatus.APPROVED,
        supplier=other_supplier,
        destination_warehouse=other_warehouse,
        created_by=other_user,
        updated_by=other_user,
    )
    PurchaseOrderLine.objects.create(
        tenant=other_tenant,
        purchase_order=other_order,
        product=other_product,
        product_sku=other_product.sku,
        product_name=other_product.name,
        unit_of_measure="PCS",
        quantity=Decimal("10.0000"),
        received_quantity=Decimal("0.0000"),
        unit_price=Decimal("100.0000"),
        line_total=Decimal("1000.0000"),
        position=1,
        created_by=other_user,
        updated_by=other_user,
    )
    receipt = create_goods_receipt(actor=actor, tenant=tenant, data=_receipt_payload(purchase_order))
    post_goods_receipt(actor=actor, receipt=receipt)
    other_order_line = other_order.lines.first()
    other_order_line.refresh_from_db()
    assert other_order_line.received_quantity == Decimal("0.0000")