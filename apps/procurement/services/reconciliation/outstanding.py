from decimal import Decimal

from apps.procurement.exceptions import ProcurementReconciliationError


def line_outstanding(order_line):
    if order_line is None:
        raise ProcurementReconciliationError("Purchase order line is required.")
    quantity = Decimal(order_line.quantity or 0)
    received = Decimal(order_line.received_quantity or 0)
    outstanding = quantity - received
    if outstanding < 0:
        outstanding = Decimal("0")
    return outstanding


def compute_outstanding(order):
    if order is None:
        raise ProcurementReconciliationError("Purchase order is required.")
    total_quantity = Decimal("0")
    total_received = Decimal("0")
    lines = order.lines.active()
    for line in lines:
        total_quantity += Decimal(line.quantity or 0)
        total_received += Decimal(line.received_quantity or 0)
    outstanding = total_quantity - total_received
    if outstanding < 0:
        outstanding = Decimal("0")
    return {
        "total_quantity": total_quantity,
        "total_received": total_received,
        "outstanding": outstanding,
    }