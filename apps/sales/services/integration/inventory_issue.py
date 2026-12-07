# apps/sales/services/integration/inventory_issue.py

from decimal import Decimal

from apps.inventory.constants import MovementType, ReferenceType as InventoryReferenceType
from apps.inventory.services.posting import IssueService, MovementRequest, ReversalService
from apps.sales.exceptions import InventoryIntegrationError

__all__ = ["InventoryIssueIntegration"]


class InventoryIssueIntegration:
    @staticmethod
    def issue_for_dispatch(*, actor, dispatch, request=None):
        order = dispatch.order
        if order is None:
            raise InventoryIntegrationError("Dispatch must be attached to an order.")
        movements = []
        for line in order.lines.active().filter(status__in=["reserved", "partially_reserved", "picked", "packed"]):
            if line.product_id is None or line.warehouse_id is None:
                continue
            quantity = line.quantity_fulfilled or line.quantity_ordered
            try:
                result = IssueService.post(MovementRequest(
                    tenant=order.tenant,
                    product=line.product,
                    warehouse=line.warehouse,
                    movement_type=MovementType.ISSUE,
                    quantity=quantity,
                    reference_type=InventoryReferenceType.SALES_ORDER,
                    reference_id=str(order.pk),
                    reason="sales_dispatch",
                    note=f"Dispatch {dispatch.dispatch_number}",
                    occurred_at=None,
                    idempotency_key=f"sales-dispatch-{dispatch.pk}-{line.pk}",
                    actor=actor,
                    metadata={"sales_order_id": str(order.pk), "sales_order_line_id": str(line.pk), "dispatch_id": str(dispatch.pk)},
                ))
            except Exception as exc:
                raise InventoryIntegrationError("Failed to post stock issue for dispatch.", details={"line_id": str(line.pk), "reason": str(exc)}) from exc
            movements.append({"line_id": str(line.pk), "result": result})
        return movements

    @staticmethod
    def reverse_dispatch_issue(*, actor, dispatch, line_ids=None, note="", request=None):
        order = dispatch.order
        if order is None:
            raise InventoryIntegrationError("Dispatch must be attached to an order.")
        reversed_count = 0
        qs = order.lines.active().filter(status="dispatched")
        if line_ids is not None:
            qs = qs.filter(pk__in=line_ids)
        for line in qs:
            movement = getattr(line, "stock_movement", None)
            if movement is None:
                continue
            try:
                ReversalService.reverse_movement(
                    movement=movement,
                    idempotency_key=f"sales-dispatch-reverse-{dispatch.pk}-{line.pk}",
                    actor=actor,
                    note=note,
                    metadata={"dispatch_id": str(dispatch.pk), "sales_order_id": str(order.pk), "sales_order_line_id": str(line.pk)},
                )
            except Exception as exc:
                raise InventoryIntegrationError("Failed to reverse stock for dispatch.", details={"line_id": str(line.pk), "reason": str(exc)}) from exc
            reversed_count += 1
        return reversed_count

    @staticmethod
    def issue_for_fulfilment(*, actor, fulfilment, request=None):
        order = fulfilment.order
        if order is None:
            raise InventoryIntegrationError("Fulfilment must be attached to an order.")
        movements = []
        for line in order.lines.active().filter(status__in=["reserved", "partially_reserved", "picked", "packed"]):
            if line.product_id is None or line.warehouse_id is None:
                continue
            quantity = line.quantity_fulfilled or line.quantity_ordered
            try:
                result = IssueService.post(MovementRequest(
                    tenant=order.tenant,
                    product=line.product,
                    warehouse=line.warehouse,
                    movement_type=MovementType.ISSUE,
                    quantity=quantity,
                    reference_type=InventoryReferenceType.SALES_ORDER,
                    reference_id=str(order.pk),
                    reason="sales_fulfilment",
                    note=f"Fulfilment {fulfilment.fulfilment_number}",
                    occurred_at=None,
                    idempotency_key=f"sales-fulfilment-{fulfilment.pk}-{line.pk}",
                    actor=actor,
                    metadata={"sales_order_id": str(order.pk), "sales_order_line_id": str(line.pk), "fulfilment_id": str(fulfilment.pk)},
                ))
            except Exception as exc:
                raise InventoryIntegrationError("Failed to post stock issue for fulfilment.", details={"line_id": str(line.pk), "reason": str(exc)}) from exc
            movements.append({"line_id": str(line.pk), "result": result})
        return movements

    @staticmethod
    def reverse_fulfilment_issue(*, actor, fulfilment, note="", request=None):
        order = fulfilment.order
        if order is None:
            raise InventoryIntegrationError("Fulfilment must be attached to an order.")
        reversed_count = 0
        for line in order.lines.active().filter(status="dispatched"):
            movement = getattr(line, "stock_movement", None)
            if movement is None:
                continue
            try:
                ReversalService.reverse_movement(
                    movement=movement,
                    idempotency_key=f"sales-fulfilment-reverse-{fulfilment.pk}-{line.pk}",
                    actor=actor,
                    note=note,
                    metadata={"fulfilment_id": str(fulfilment.pk), "sales_order_id": str(order.pk), "sales_order_line_id": str(line.pk)},
                )
            except Exception as exc:
                raise InventoryIntegrationError("Failed to reverse stock for fulfilment.", details={"line_id": str(line.pk), "reason": str(exc)}) from exc
            reversed_count += 1
        return reversed_count