from decimal import Decimal

from apps.procurement.constants import ProcurementEvent, PurchaseOrderStatus
from apps.procurement.exceptions import ProcurementReconciliationError
from apps.procurement.models import PurchaseOrderLine
from apps.procurement.services.audit import ProcurementAudit


def recompute_order_receipt_status(*, actor, order):
    if order is None:
        raise ProcurementReconciliationError("Purchase order is required.")

    if order.status in (PurchaseOrderStatus.CANCELLED, PurchaseOrderStatus.CLOSED, PurchaseOrderStatus.REJECTED):
        return order

    total_quantity = Decimal("0")
    total_received = Decimal("0")
    for line in PurchaseOrderLine.objects.for_order(order.pk):
        total_quantity += Decimal(line.quantity or 0)
        total_received += Decimal(line.received_quantity or 0)

    if total_received <= Decimal("0"):
        return order

    if total_received >= total_quantity:
        if order.status != PurchaseOrderStatus.FULLY_RECEIVED:
            before = order
            order.mark_fully_received(by=actor.user)
            ProcurementAudit.record_order(order=order, actor=actor, tenant=order.tenant, event_code=ProcurementEvent.ORDER_FULLY_RECEIVED, before=before)
        return order

    if order.status != PurchaseOrderStatus.PARTIALLY_RECEIVED:
        before = order
        order.mark_partially_received(by=actor.user)
        ProcurementAudit.record_order(order=order, actor=actor, tenant=order.tenant, event_code=ProcurementEvent.ORDER_PARTIALLY_RECEIVED, before=before)
    return order