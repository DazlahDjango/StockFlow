from django.db import transaction

from apps.procurement.access.assertions import ProcurementAssertions
from apps.procurement.constants import GoodsReceiptStatus, ProcurementEvent
from apps.procurement.exceptions import ProcurementValidationError
from apps.procurement.models import GoodsReceipt, GoodsReceiptLine
from apps.procurement.services.audit import ProcurementAudit
from apps.procurement.services.sequence.generator import issue_sequence_number
from apps.procurement.validators import validate_receipt_line_quantity


@transaction.atomic
def create_goods_receipt(*, actor, tenant, data, request=None):
    ProcurementAssertions.assert_policy(actor, "procurement.receipt.create")
    ProcurementAssertions.assert_tenant(actor, tenant.pk)

    purchase_order = data.get("purchase_order")
    if purchase_order is None:
        raise ProcurementValidationError("A purchase order is required for a goods receipt.")
    ProcurementAssertions.assert_order_in_tenant(actor, purchase_order)
    ProcurementAssertions.assert_order_receivable(purchase_order)

    warehouse = data.get("warehouse") or purchase_order.destination_warehouse
    if warehouse is None:
        raise ProcurementValidationError("A destination warehouse is required for a goods receipt.")
    ProcurementAssertions.assert_tenant(actor, warehouse.tenant_id)

    supplier = data.get("supplier") or purchase_order.supplier
    if supplier is None:
        raise ProcurementValidationError("A supplier is required for a goods receipt.")
    ProcurementAssertions.assert_tenant(actor, supplier.tenant_id)

    reference = data.get("reference") or issue_sequence_number(tenant=tenant, scope="goods_receipt")
    if not reference:
        raise ProcurementValidationError("Unable to issue a goods receipt reference.")

    lines_payload = data.get("lines") or []
    if not lines_payload:
        raise ProcurementValidationError("At least one goods receipt line is required.")

    receipt = GoodsReceipt.objects.create(
        tenant=tenant,
        reference=reference,
        status=GoodsReceiptStatus.DRAFT,
        purchase_order=purchase_order,
        supplier=supplier,
        warehouse=warehouse,
        received_by=data.get("received_by") or actor.user,
        supplier_reference=data.get("supplier_reference", "") or "",
        tracking_number=data.get("tracking_number", "") or "",
        notes=data.get("notes", "") or "",
        external_reference=data.get("external_reference", "") or "",
        created_by=actor.user,
        updated_by=actor.user,
    )

    _write_lines(actor=actor, tenant=tenant, receipt=receipt, lines=lines_payload)

    ProcurementAudit.record_receipt(receipt=receipt, actor=actor, tenant=tenant, event_code=ProcurementEvent.RECEIPT_CREATED)
    return receipt


def _write_lines(*, actor, tenant, receipt, lines):
    order_lines_by_id = {line.pk: line for line in receipt.purchase_order.lines.active()}
    seen_positions = set()

    for index, payload in enumerate(lines, start=1):
        position = payload.get("position", index)
        if position in seen_positions:
            raise ProcurementValidationError("Goods receipt line positions must be unique.", details={"position": position})
        seen_positions.add(position)

        order_line = payload.get("purchase_order_line")
        if order_line is None:
            raise ProcurementValidationError("Each receipt line must reference a purchase order line.")
        if order_line.pk not in order_lines_by_id:
            raise ProcurementValidationError("Receipt line references a purchase order line outside this order.", details={"order_line_id": str(order_line.pk)})
        ProcurementAssertions.assert_order_line_belongs_to_order(actor, order_line, receipt.purchase_order)

        quantity = payload.get("quantity")
        validate_receipt_line_quantity(quantity)
        ProcurementAssertions.assert_receipt_quantity_within_outstanding(quantity, order_line)

        GoodsReceiptLine.objects.create(
            tenant=tenant,
            goods_receipt=receipt,
            purchase_order_line=order_line,
            product=payload.get("product") or order_line.product,
            product_sku=payload.get("product_sku", order_line.product_sku) or "",
            product_name=payload.get("product_name", order_line.product_name) or "",
            unit_of_measure=payload.get("unit_of_measure", order_line.unit_of_measure) or "",
            quantity=quantity,
            status="draft",
            position=position,
            notes=payload.get("notes", "") or "",
            created_by=actor.user,
            updated_by=actor.user,
        )