from decimal import Decimal

from apps.procurement.constants import ReceiptLineStatus
from apps.procurement.exceptions import ProcurementIntegrationError


def _resolve_ledger_service():
    try:
        from apps.inventory.services.posting import LedgerService, MovementRequest
    except ImportError as exc:
        raise ProcurementIntegrationError(
            "Inventory ledger service is unavailable.",
            details={"error": str(exc)},
        ) from exc
    return LedgerService, MovementRequest


def _resolve_receipt_movement_type():
    try:
        from apps.inventory.constants import MovementType
    except ImportError as exc:
        raise ProcurementIntegrationError(
            "Inventory movement types are unavailable.",
            details={"error": str(exc)},
        ) from exc
    for name in ("RECEIPT", "PURCHASE_RECEIPT", "GOODS_RECEIPT", "INBOUND_RECEIPT"):
        value = getattr(MovementType, name, None)
        if value is not None:
            return value
    raise ProcurementIntegrationError("Inventory does not define a receipt movement type.")


def _resolve_reversal_movement_type():
    try:
        from apps.inventory.constants import MovementType
    except ImportError as exc:
        raise ProcurementIntegrationError(
            "Inventory movement types are unavailable.",
            details={"error": str(exc)},
        ) from exc
    for name in ("REVERSAL", "REVERSE_RECEIPT", "PURCHASE_REVERSAL", "REVERSAL_INBOUND", "ADJUSTMENT_IN"):
        value = getattr(MovementType, name, None)
        if value is not None:
            return value
    raise ProcurementIntegrationError("Inventory does not define a receipt reversal movement type.")


def _resolve_reference_type():
    try:
        from apps.inventory.constants import ReferenceType
    except ImportError as exc:
        raise ProcurementIntegrationError(
            "Inventory reference types are unavailable.",
            details={"error": str(exc)},
        ) from exc
    for name in ("PROCUREMENT_RECEIPT", "GOODS_RECEIPT", "PURCHASE_ORDER", "RECEIPT"):
        value = getattr(ReferenceType, name, None)
        if value is not None:
            return value
    raise ProcurementIntegrationError("Inventory does not define a procurement receipt reference type.")


def post_receipt_to_inventory(*, actor, tenant, receipt, lines):
    if tenant is None:
        raise ProcurementIntegrationError("Tenant is required to post a receipt to inventory.")
    if receipt is None:
        raise ProcurementIntegrationError("Goods receipt is required for inventory posting.")
    if getattr(receipt, "warehouse_id", None) is None:
        raise ProcurementIntegrationError("Receipt warehouse is required for inventory posting.")

    ledger_service, movement_request_cls = _resolve_ledger_service()
    if ledger_service is None or movement_request_cls is None:
        raise ProcurementIntegrationError("Inventory ledger service is unavailable.")

    movement_type = _resolve_receipt_movement_type()
    reference_type = _resolve_reference_type()

    posted = []
    for line in lines:
        if line.status != ReceiptLineStatus.POSTED:
            continue
        quantity = Decimal(line.quantity or 0)
        if quantity <= 0:
            continue
        request = movement_request_cls(
            tenant=tenant,
            product=line.product,
            warehouse=receipt.warehouse,
            movement_type=movement_type,
            quantity=quantity,
            reference_type=reference_type,
            reference_id=f"{receipt.reference}:{line.pk}",
            note=line.notes or "",
            idempotency_key=f"procurement.receipt.post:{receipt.pk}:{line.pk}",
            actor=actor,
            metadata={
                "audit_event": "procurement.receipt.posted",
                "procurement_receipt_id": str(receipt.pk),
                "procurement_receipt_reference": receipt.reference,
                "procurement_receipt_line_id": str(line.pk),
            },
        )
        result = ledger_service.post(request)
        posted.append(result)
    return posted


def reverse_receipt_in_inventory(*, actor, tenant, receipt, lines):
    if tenant is None:
        raise ProcurementIntegrationError("Tenant is required to reverse a receipt in inventory.")
    if receipt is None:
        raise ProcurementIntegrationError("Goods receipt is required for inventory reversal.")
    if getattr(receipt, "warehouse_id", None) is None:
        raise ProcurementIntegrationError("Receipt warehouse is required for inventory reversal.")

    ledger_service, movement_request_cls = _resolve_ledger_service()
    if ledger_service is None or movement_request_cls is None:
        raise ProcurementIntegrationError("Inventory ledger service is unavailable.")

    movement_type = _resolve_reversal_movement_type()
    reference_type = _resolve_reference_type()

    reversed_movements = []
    for line in lines:
        if line.status != ReceiptLineStatus.REVERSED:
            continue
        quantity = Decimal(line.quantity or 0)
        if quantity <= 0:
            continue
        request = movement_request_cls(
            tenant=tenant,
            product=line.product,
            warehouse=receipt.warehouse,
            movement_type=movement_type,
            quantity=quantity,
            reference_type=reference_type,
            reference_id=f"{receipt.reference}:{line.pk}:reverse",
            note=line.notes or "",
            idempotency_key=f"procurement.receipt.reverse:{receipt.pk}:{line.pk}",
            actor=actor,
            metadata={
                "audit_event": "procurement.receipt.reversed",
                "procurement_receipt_id": str(receipt.pk),
                "procurement_receipt_reference": receipt.reference,
                "procurement_receipt_line_id": str(line.pk),
            },
        )
        result = ledger_service.post(request)
        reversed_movements.append(result)
    return reversed_movements