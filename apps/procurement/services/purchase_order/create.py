from django.db import transaction

from apps.procurement.access.assertions import ProcurementAssertions
from apps.procurement.constants import ProcurementEvent, PurchaseOrderPriority, PurchaseOrderStatus
from apps.procurement.exceptions import ProcurementValidationError
from apps.procurement.models import PurchaseOrder, PurchaseOrderLine
from apps.procurement.services.audit import ProcurementAudit
from apps.procurement.services.sequence.generator import issue_sequence_number
from apps.procurement.validators import (
    validate_order_line_discount_percent,
    validate_order_line_quantity,
    validate_order_line_tax_percent,
    validate_order_line_unit_price,
)


@transaction.atomic
def create_purchase_order(*, actor, tenant, data, request=None):
    ProcurementAssertions.assert_policy(actor, "procurement.order.create")
    ProcurementAssertions.assert_tenant(actor, tenant.pk)

    supplier = data.get("supplier")
    if supplier is None:
        raise ProcurementValidationError("A supplier is required for a purchase order.")
    ProcurementAssertions.assert_tenant(actor, supplier.tenant_id)

    destination_warehouse = data.get("destination_warehouse")
    if destination_warehouse is not None:
        ProcurementAssertions.assert_tenant(actor, destination_warehouse.tenant_id)

    source_request = data.get("source_request")
    if source_request is not None:
        ProcurementAssertions.assert_request_in_tenant(actor, source_request)

    reference = data.get("reference") or issue_sequence_number(tenant=tenant, scope="purchase_order")
    if not reference:
        raise ProcurementValidationError("Unable to issue a purchase order reference.")

    lines_payload = data.get("lines") or []
    if not lines_payload:
        raise ProcurementValidationError("At least one purchase order line is required.")

    order = PurchaseOrder.objects.create(
        tenant=tenant,
        reference=reference,
        status=PurchaseOrderStatus.DRAFT,
        priority=data.get("priority") or PurchaseOrderPriority.NORMAL,
        supplier=supplier,
        supplier_reference=data.get("supplier_reference", "") or "",
        destination_warehouse=destination_warehouse,
        source_request=source_request,
        requested_by=data.get("requested_by") or actor.user,
        currency=data.get("currency", "") or "",
        expected_delivery_date=data.get("expected_delivery_date"),
        tracking_number=data.get("tracking_number", "") or "",
        notes=data.get("notes", "") or "",
        external_reference=data.get("external_reference", "") or "",
        created_by=actor.user,
        updated_by=actor.user,
    )

    _write_lines(actor=actor, tenant=tenant, purchase_order=order, lines=lines_payload)

    ProcurementAudit.record_order(order=order, actor=actor, tenant=tenant, event_code=ProcurementEvent.ORDER_CREATED)
    return order


def _write_lines(*, actor, tenant, purchase_order, lines):
    seen_positions = set()
    for index, payload in enumerate(lines, start=1):
        position = payload.get("position", index)
        if position in seen_positions:
            raise ProcurementValidationError("Purchase order line positions must be unique.", details={"position": position})
        seen_positions.add(position)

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


def _compute_line_total(*, quantity, unit_price, discount_percent, tax_percent):
    from decimal import Decimal
    quantity = Decimal(quantity or 0)
    unit_price = Decimal(unit_price or 0)
    discount_percent = Decimal(discount_percent or 0)
    tax_percent = Decimal(tax_percent or 0)
    gross = quantity * unit_price
    discount = gross * (discount_percent / Decimal("100"))
    net = gross - discount
    tax = net * (tax_percent / Decimal("100"))
    return (net + tax).quantize(Decimal("0.0001"))