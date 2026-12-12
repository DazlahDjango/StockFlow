from django.db import transaction

from apps.procurement.access.assertions import ProcurementAssertions
from apps.procurement.constants import ProcurementEvent
from apps.procurement.exceptions import ProcurementValidationError
from apps.procurement.models import PurchaseRequest, PurchaseRequestLine
from apps.procurement.services.audit import ProcurementAudit
from apps.procurement.validators import validate_order_line_quantity, validate_order_line_unit_price


@transaction.atomic
def update_purchase_request(*, actor, purchase_request, data, request=None):
    ProcurementAssertions.assert_policy(actor, "procurement.request.edit")
    ProcurementAssertions.assert_request_in_tenant(actor, purchase_request)
    ProcurementAssertions.assert_request_mutable(purchase_request)

    before = purchase_request

    warehouse = data.get("warehouse", purchase_request.warehouse)
    preferred_supplier = data.get("preferred_supplier", purchase_request.preferred_supplier)
    if warehouse is not None:
        ProcurementAssertions.assert_tenant(actor, warehouse.tenant_id)
    if preferred_supplier is not None:
        ProcurementAssertions.assert_tenant(actor, preferred_supplier.tenant_id)

    purchase_request.title = data.get("title", purchase_request.title)
    purchase_request.warehouse = warehouse
    purchase_request.preferred_supplier = preferred_supplier
    purchase_request.currency = data.get("currency", purchase_request.currency)
    purchase_request.notes = data.get("notes", purchase_request.notes)
    purchase_request.external_reference = data.get("external_reference", purchase_request.external_reference)
    purchase_request.updated_by = actor.user
    purchase_request.save()

    if "lines" in data:
        _rewrite_lines(actor=actor, purchase_request=purchase_request, lines=data["lines"] or [])

    ProcurementAudit.record_request(request_obj=purchase_request, actor=actor, tenant=purchase_request.tenant, event_code=ProcurementEvent.REQUEST_UPDATED, before=before)
    return purchase_request


def _rewrite_lines(*, actor, purchase_request, lines):
    tenant = purchase_request.tenant
    existing = {line.pk: line for line in PurchaseRequestLine.objects.for_request(purchase_request.pk)}

    seen_positions = set()
    retained_ids = set()

    for index, payload in enumerate(lines, start=1):
        position = payload.get("position", index)
        if position in seen_positions:
            raise ProcurementValidationError("Purchase request line positions must be unique.", details={"position": position})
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
        estimated_unit_price = payload.get("estimated_unit_price", 0)
        validate_order_line_quantity(quantity)
        validate_order_line_unit_price(estimated_unit_price)

        product = payload.get("product")
        if product is not None:
            ProcurementAssertions.assert_tenant(actor, product.tenant_id)

        line_total = (quantity or 0) * (estimated_unit_price or 0)

        line_id = payload.get("id")
        if line_id and line_id in existing:
            line = existing[line_id]
            line.product = product
            line.product_sku = payload.get("product_sku", line.product_sku) or ""
            line.product_name = payload.get("product_name", line.product_name) or ""
            line.unit_of_measure = payload.get("unit_of_measure", line.unit_of_measure) or ""
            line.quantity = quantity
            line.estimated_unit_price = estimated_unit_price
            line.line_total = line_total
            line.position = position
            line.notes = payload.get("notes", line.notes) or ""
            line.updated_by = actor.user
            line.save()
        else:
            PurchaseRequestLine.objects.create(
                tenant=tenant,
                purchase_request=purchase_request,
                product=product,
                product_sku=payload.get("product_sku", "") or "",
                product_name=payload.get("product_name", "") or "",
                unit_of_measure=payload.get("unit_of_measure", "") or "",
                quantity=quantity,
                estimated_unit_price=estimated_unit_price,
                line_total=line_total,
                position=position,
                notes=payload.get("notes", "") or "",
                created_by=actor.user,
                updated_by=actor.user,
            )