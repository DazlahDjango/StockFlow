from django.db import transaction

from apps.procurement.access.assertions import ProcurementAssertions
from apps.procurement.constants import ProcurementEvent
from apps.procurement.exceptions import ProcurementValidationError
from apps.procurement.models import GoodsReceiptLine
from apps.procurement.services.audit import ProcurementAudit
from apps.procurement.validators import validate_receipt_line_quantity


@transaction.atomic
def update_goods_receipt(*, actor, receipt, data, request=None):
    ProcurementAssertions.assert_policy(actor, "procurement.receipt.edit")
    ProcurementAssertions.assert_receipt_in_tenant(actor, receipt)
    ProcurementAssertions.assert_receipt_mutable(receipt)

    before = receipt

    warehouse = data.get("warehouse", receipt.warehouse)
    if warehouse is not None:
        ProcurementAssertions.assert_tenant(actor, warehouse.tenant_id)

    receipt.warehouse = warehouse
    receipt.supplier_reference = data.get("supplier_reference", receipt.supplier_reference)
    receipt.tracking_number = data.get("tracking_number", receipt.tracking_number)
    receipt.notes = data.get("notes", receipt.notes)
    receipt.external_reference = data.get("external_reference", receipt.external_reference)
    receipt.updated_by = actor.user
    receipt.save()

    if "lines" in data:
        _rewrite_lines(actor=actor, receipt=receipt, lines=data["lines"] or [])

    ProcurementAudit.record_receipt(receipt=receipt, actor=actor, tenant=receipt.tenant, event_code=ProcurementEvent.RECEIPT_UPDATED, before=before)
    return receipt


def _rewrite_lines(*, actor, receipt, lines):
    tenant = receipt.tenant
    order_lines_by_id = {line.pk: line for line in receipt.purchase_order.lines.active()}
    existing = {line.pk: line for line in GoodsReceiptLine.objects.for_receipt(receipt.pk)}

    seen_positions = set()
    retained_ids = set()

    for index, payload in enumerate(lines, start=1):
        position = payload.get("position", index)
        if position in seen_positions:
            raise ProcurementValidationError("Goods receipt line positions must be unique.", details={"position": position})
        seen_positions.add(position)
        line_id = payload.get("id")
        if line_id and line_id in existing:
            retained_ids.add(line_id)

    for line_id, line in existing.items():
        if line_id not in retained_ids:
            line.soft_delete(by=actor.user)

    for index, payload in enumerate(lines, start=1):
        position = payload.get("position", index)

        order_line = payload.get("purchase_order_line")
        if order_line is None:
            raise ProcurementValidationError("Each receipt line must reference a purchase order line.")
        if order_line.pk not in order_lines_by_id:
            raise ProcurementValidationError("Receipt line references a purchase order line outside this order.", details={"order_line_id": str(order_line.pk)})
        ProcurementAssertions.assert_order_line_belongs_to_order(actor, order_line, receipt.purchase_order)

        quantity = payload.get("quantity")
        validate_receipt_line_quantity(quantity)
        ProcurementAssertions.assert_receipt_quantity_within_outstanding(quantity, order_line)

        line_id = payload.get("id")
        if line_id and line_id in existing:
            line = existing[line_id]
            line.purchase_order_line = order_line
            line.product = payload.get("product") or order_line.product
            line.product_sku = payload.get("product_sku", line.product_sku) or ""
            line.product_name = payload.get("product_name", line.product_name) or ""
            line.unit_of_measure = payload.get("unit_of_measure", line.unit_of_measure) or ""
            line.quantity = quantity
            line.position = position
            line.notes = payload.get("notes", line.notes) or ""
            line.updated_by = actor.user
            line.save()
        else:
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