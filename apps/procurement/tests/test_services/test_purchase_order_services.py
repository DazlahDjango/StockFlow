import pytest
from decimal import Decimal

from apps.procurement.constants import PurchaseOrderStatus
from apps.procurement.exceptions import (
    ProcurementPermissionDenied,
    ProcurementValidationError,
    PurchaseOrderNotFoundError,
    PurchaseOrderStateTransitionError,
)
from apps.procurement.models import PurchaseOrder
from apps.procurement.services.purchase_order import (
    approve_purchase_order,
    cancel_purchase_order,
    close_purchase_order,
    create_purchase_order,
    get_purchase_order,
    list_purchase_orders,
    reject_purchase_order,
    submit_purchase_order,
    update_purchase_order,
)


pytestmark = pytest.mark.django_db


def _order_line(product, quantity="10.0000", price="100.0000"):
    return {
        "product": product,
        "product_sku": product.sku,
        "product_name": product.name,
        "unit_of_measure": "PCS",
        "quantity": Decimal(quantity),
        "unit_price": Decimal(price),
        "discount_percent": Decimal("0.00"),
        "tax_percent": Decimal("0.00"),
        "position": 1,
    }


def test_create_purchase_order_success(actor, tenant, warehouse, supplier, product):
    result = create_purchase_order(
        actor=actor,
        tenant=tenant,
        data={
            "supplier": supplier,
            "destination_warehouse": warehouse,
            "currency": "KES",
            "lines": [_order_line(product)],
        },
    )
    assert result.pk is not None
    assert result.status == PurchaseOrderStatus.DRAFT
    line = result.lines.first()
    assert line.quantity == Decimal("10.0000")
    assert line.line_total == Decimal("1000.0000")


def test_create_purchase_order_requires_supplier(actor, tenant, warehouse, product):
    with pytest.raises(ProcurementValidationError):
        create_purchase_order(actor=actor, tenant=tenant, data={"destination_warehouse": warehouse, "lines": [_order_line(product)]})


def test_create_purchase_order_requires_lines(actor, tenant, supplier):
    with pytest.raises(ProcurementValidationError):
        create_purchase_order(actor=actor, tenant=tenant, data={"supplier": supplier, "lines": []})


def test_create_purchase_order_rejects_cross_tenant_supplier(actor, tenant, other_supplier, product):
    with pytest.raises(Exception):
        create_purchase_order(actor=actor, tenant=tenant, data={"supplier": other_supplier, "lines": [_order_line(product)]})


def test_create_purchase_order_computes_discount_and_tax(actor, tenant, supplier, product):
    payload = _order_line(product, quantity="10.0000", price="100.0000")
    payload["discount_percent"] = Decimal("10.00")
    payload["tax_percent"] = Decimal("16.00")
    result = create_purchase_order(actor=actor, tenant=tenant, data={"supplier": supplier, "lines": [payload]})
    line = result.lines.first()
    assert line.line_total == Decimal("1044.0000")


def test_update_purchase_order_success(actor, purchase_order):
    result = update_purchase_order(actor=actor, purchase_order=purchase_order, data={"notes": "Updated note"})
    assert result.notes == "Updated note"


def test_update_purchase_order_rejects_non_draft(actor, purchase_order):
    purchase_order.mark_pending_approval(by=None)
    purchase_order.save()
    with pytest.raises(ProcurementPermissionDenied):
        update_purchase_order(actor=actor, purchase_order=purchase_order, data={"notes": "X"})


def test_submit_purchase_order_success(actor, purchase_order):
    result = submit_purchase_order(actor=actor, purchase_order=purchase_order)
    assert result.status == PurchaseOrderStatus.PENDING_APPROVAL
    assert result.submitted_at is not None


def test_submit_purchase_order_without_lines_fails(actor, tenant, supplier):
    order = PurchaseOrder.objects.create(tenant=tenant, reference="PO-EMPTY-0001", status=PurchaseOrderStatus.DRAFT, supplier=supplier)
    with pytest.raises(ProcurementValidationError):
        submit_purchase_order(actor=actor, purchase_order=order)


def test_approve_purchase_order_success(actor, purchase_order):
    submit_purchase_order(actor=actor, purchase_order=purchase_order)
    result = approve_purchase_order(actor=actor, purchase_order=purchase_order, note="ok")
    assert result.status == PurchaseOrderStatus.APPROVED
    assert result.approved_by_id == int(actor.user_id)
    assert result.approved_at is not None


def test_approve_purchase_order_from_draft_fails(actor, purchase_order):
    with pytest.raises(PurchaseOrderStateTransitionError):
        approve_purchase_order(actor=actor, purchase_order=purchase_order)


def test_reject_purchase_order_success(actor, purchase_order):
    submit_purchase_order(actor=actor, purchase_order=purchase_order)
    result = reject_purchase_order(actor=actor, purchase_order=purchase_order, reason="Too expensive")
    assert result.status == PurchaseOrderStatus.REJECTED
    assert result.rejected_at is not None


def test_reject_purchase_order_requires_reason(actor, purchase_order):
    submit_purchase_order(actor=actor, purchase_order=purchase_order)
    with pytest.raises(Exception):
        reject_purchase_order(actor=actor, purchase_order=purchase_order, reason="")


def test_reject_purchase_order_from_draft_fails(actor, purchase_order):
    with pytest.raises(PurchaseOrderStateTransitionError):
        reject_purchase_order(actor=actor, purchase_order=purchase_order, reason="no")


def test_cancel_purchase_order_success(actor, purchase_order):
    result = cancel_purchase_order(actor=actor, purchase_order=purchase_order, reason="changed plan")
    assert result.status == PurchaseOrderStatus.CANCELLED
    assert result.cancelled_at is not None


def test_cancel_purchase_order_from_approved_succeeds(actor, purchase_order):
    submit_purchase_order(actor=actor, purchase_order=purchase_order)
    approve_purchase_order(actor=actor, purchase_order=purchase_order)
    result = cancel_purchase_order(actor=actor, purchase_order=purchase_order, reason="supplier dropped")
    assert result.status == PurchaseOrderStatus.CANCELLED


def test_cancel_purchase_order_from_fully_received_fails(actor, purchase_order):
    submit_purchase_order(actor=actor, purchase_order=purchase_order)
    approve_purchase_order(actor=actor, purchase_order=purchase_order)
    purchase_order.mark_fully_received(by=None)
    purchase_order.save()
    with pytest.raises(ProcurementPermissionDenied):
        cancel_purchase_order(actor=actor, purchase_order=purchase_order, reason="x")


def test_close_purchase_order_success(actor, purchase_order):
    submit_purchase_order(actor=actor, purchase_order=purchase_order)
    approve_purchase_order(actor=actor, purchase_order=purchase_order)
    result = close_purchase_order(actor=actor, purchase_order=purchase_order)
    assert result.status == PurchaseOrderStatus.CLOSED
    assert result.closed_at is not None


def test_close_purchase_order_from_cancelled_fails(actor, purchase_order):
    cancel_purchase_order(actor=actor, purchase_order=purchase_order, reason="cancel")
    with pytest.raises(ProcurementPermissionDenied):
        close_purchase_order(actor=actor, purchase_order=purchase_order)


def test_get_purchase_order_success(actor, tenant, purchase_order):
    result = get_purchase_order(actor=actor, tenant=tenant, order_id=purchase_order.pk)
    assert result.pk == purchase_order.pk


def test_get_purchase_order_missing(actor, tenant):
    import uuid
    with pytest.raises(PurchaseOrderNotFoundError):
        get_purchase_order(actor=actor, tenant=tenant, order_id=uuid.uuid4())


def test_list_purchase_orders_scopes_to_tenant(actor, tenant, purchase_order):
    qs = list_purchase_orders(actor=actor, tenant=tenant)
    assert qs.count() == 1


def test_list_purchase_orders_filters_by_status(actor, tenant, purchase_order):
    qs = list_purchase_orders(actor=actor, tenant=tenant, filters={"status": PurchaseOrderStatus.DRAFT})
    assert qs.count() == 1
    qs = list_purchase_orders(actor=actor, tenant=tenant, filters={"status": PurchaseOrderStatus.APPROVED})
    assert qs.count() == 0