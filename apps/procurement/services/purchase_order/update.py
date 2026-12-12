from django.db import transaction

from apps.procurement.access.assertions import ProcurementAssertions
from apps.procurement.constants import ProcurementEvent, PurchaseOrderStatus
from apps.procurement.exceptions import ProcurementValidationError
from apps.procurement.models import PurchaseOrderLine
from apps.procurement.services.audit import ProcurementAudit
from apps.procurement.services.purchase_order.create import _compute_line_total
from apps.procurement.validators import (
    validate_order_line_discount_percent,
    validate_order_line_quantity,
    validate_order_line_tax_percent,
    validate_order_line_unit_price,
)


@transaction.atomic
def update_purchase_order(*, actor, purchase_order, data, request=None):
    ProcurementAssertions.assert_policy(actor, "procurement.order.edit")
    ProcurementAssertions.assert_order_in_tenant(actor, purchase_order)
    ProcurementAssertions.assert_order_mutable(purchase_order)

    before = purchase_order

    supplier = data.get("supplier", purchase_order.supplier)
    if supplier is not None:
        ProcurementAssertions.assert_tenant(actor, supplier.tenant_id)

    destination_warehouse = data.get("destination_warehouse", purchase_order.destination_warehouse)
    if destination_warehouse is not None:
        ProcurementAssertions.assert_tenant(actor, destination_warehouse.tenant_id)

    purchase_order.supplier = supplier
    purchase_order.supplier_reference = data.get("supplier_reference", purchase_order.supplier_reference)
    purchase_order.destination_warehouse = destination_warehouse
    purchase_order.priority = data.get("priority", purchase_order.priority)
    purchase_order.currency = data.get("currency", purchase_order.currency)
    purchase_order.expected_delivery_date = data.get("expected_delivery_date", purchase_order.expected_delivery_date)
    purchase_order.tracking_number = data.get("tracking_number", purchase_order.tracking_number)
    purchase_order.notes = data.get("notes", purchase_order.notes)
    purchase_order.external_reference = data.get("external_reference", purchase_order.external_reference)
    purchase_order.updated_by = actor.user
    purchase_order.save()

    if "lines" in data:
        _rewrite_lines(actor=actor, purchase_order=purchase_order, lines=data["lines"] or [])

    ProcurementAudit.record_order(order=purchase_order, actor=actor, tenant=purchase_order.tenant, event_code=ProcurementEvent.ORDER_UPDATED, before=before)
    return purchase_order


def _rewrite_lines(*, actor, purchase_order, lines):
    tenant = purchase_order.tenant
    existing = {line.pk: line for line in PurchaseOrderLine.objects.for_order(purchase_order.pk)}

    seen_positions = set()
    retained_ids = set()

    for index, payload in enumerate(lines, start=1):
        position = payload.get("position", index)
        if position in seen_positions:
            raise ProcurementValidationError("Purchase order line positions must be unique.", details={"position": position})
        seen_positions.add(position)
        line_id = payload.get("id")
        if line_id and line_id in existing:
            retained_ids.add(line_id)

    for line_id, line in existing.items():
        if line_id not in retained_ids:
            line.soft_delete(by=actor.user)

    for index, payload in enumerate(lines, start=1):
        position = payload.get("position", index)

        quantity = payload.get("quantity")
        unit_price = payload.get("unit_price", 0)
        discount_percent = payload.get("discount_percent", 0)
        tax_percent = payload.get("tax_percent", 0)

        validate_order_line_quantity(quantity)
        validate_order_line_unit_price(unit_price)
        validate_order_line_discount_percent(discount_percent)
        validate_order_line_tax_percent(tax_percent)

        product = payload.get("product")
        if product is not None:
            ProcurementAssertions.assert_tenant(actor, product.tenant_id)

        line_total = _compute_line_total(quantity=quantity, unit_price=unit_price, discount_percent=discount_percent, tax_percent=tax_percent)

        line_id = payload.get("id")
        if line_id and line_id in existing:
            line = existing[line_id]
            line.product = product
            line.product_sku = payload.get("product_sku", line.product_sku) or ""
            line.product_name = payload.get("product_name", line.product_name) or ""
            line.unit_of_measure = payload.get("unit_of_measure", line.unit_of_measure) or ""
            line.quantity = quantity
            line.unit_price = unit_price
            line.discount_percent = discount_percent
            line.tax_percent = tax_percent
            line.line_total = line_total
            line.position = position
            line.notes = payload.get("notes", line.notes) or ""
            line.updated_by = actor.user
            line.save()
        else:
            PurchaseOrderLine.objects.create(
                tenant=tenant,
                purchase_order=purchase_order,
                product=product,
                product_sku=payload.get("product_sku", "") or "",
                product_name=payload.get("product_name", "") or "",
                unit_of_measure=payload.get("unit_of_measure", "") or "",
                quantity=quantity,
                received_quantity=0,
                unit_price=unit_price,
                discount_percent=discount_percent,
                tax_percent=tax_percent,
                line_total=line_total,
                position=position,
                notes=payload.get("notes", "") or "",
                created_by=actor.user,
                updated_by=actor.user,
            )