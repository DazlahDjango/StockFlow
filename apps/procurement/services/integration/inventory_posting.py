from decimal import Decimal

from apps.procurement.constants import ReceiptLineStatus
from apps.procurement.exceptions import ProcurementIntegrationError


def _resolve_inventory_service():
    try:
        from apps.inventory.services import movement as inventory_movement_service
    except Exception as exc:
        raise ProcurementIntegrationError("Inventory app is unavailable.", details={"error": str(exc)})
    return inventory_movement_service


def post_receipt_to_inventory(*, actor, tenant, receipt, lines):
    if tenant is None:
        raise ProcurementIntegrationError("Tenant is required to post a receipt to inventory.")
    if receipt is None:
        raise ProcurementIntegrationError("Goods receipt is required for inventory posting.")
    if receipt.warehouse is None:
        raise ProcurementIntegrationError("Receipt warehouse is required for inventory posting.")

    service = _resolve_inventory_service()
    if not hasattr(service, "post_receipt_movement"):
        raise ProcurementIntegrationError("Inventory service does not implement post_receipt_movement.")

    posted = []
    for line in lines:
        if line.status != ReceiptLineStatus.POSTED:
            continue
        quantity = Decimal(line.quantity or 0)
        if quantity <= 0:
            continue
        movement = service.post_receipt_movement(
            actor=actor,
            tenant=tenant,
            warehouse=receipt.warehouse,
            product_id=line.product_id,
            product_sku=line.product_sku,
            quantity=quantity,
            source_type="procurement.goods_receipt",
            source_id=str(receipt.pk),
            source_line_id=str(line.pk),
            reference=receipt.reference,
            reason="goods_receipt_post",
        )
        posted.append(movement)
    return posted


def reverse_receipt_in_inventory(*, actor, tenant, receipt, lines):
    if tenant is None:
        raise ProcurementIntegrationError("Tenant is required to reverse a receipt in inventory.")
    if receipt is None:
        raise ProcurementIntegrationError("Goods receipt is required for inventory reversal.")
    if receipt.warehouse is None:
        raise ProcurementIntegrationError("Receipt warehouse is required for inventory reversal.")

    service = _resolve_inventory_service()
    if not hasattr(service, "reverse_receipt_movement"):
        raise ProcurementIntegrationError("Inventory service does not implement reverse_receipt_movement.")

    reversed_movements = []
    for line in lines:
        if line.status != ReceiptLineStatus.REVERSED:
            continue
        quantity = Decimal(line.quantity or 0)
        if quantity <= 0:
            continue
        movement = service.reverse_receipt_movement(
            actor=actor,
            tenant=tenant,
            warehouse=receipt.warehouse,
            product_id=line.product_id,
            product_sku=line.product_sku,
            quantity=quantity,
            source_type="procurement.goods_receipt",
            source_id=str(receipt.pk),
            source_line_id=str(line.pk),
            reference=receipt.reference,
            reason="goods_receipt_reverse",
        )
        reversed_movements.append(movement)
    return reversed_movements