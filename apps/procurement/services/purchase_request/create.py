from django.db import transaction

from apps.procurement.access.assertions import ProcurementAssertions
from apps.procurement.constants import ProcurementEvent, PurchaseRequestStatus
from apps.procurement.exceptions import ProcurementValidationError
from apps.procurement.models import PurchaseRequest, PurchaseRequestLine
from apps.procurement.services.audit import ProcurementAudit
from apps.procurement.validators import validate_order_line_quantity, validate_order_line_unit_price
from apps.procurement.services.sequence.generator import issue_sequence_number


@transaction.atomic
def create_purchase_request(*, actor, tenant, data, request=None):
    ProcurementAssertions.assert_policy(actor, "procurement.request.create")
    ProcurementAssertions.assert_tenant(actor, tenant.pk)

    warehouse = data.get("warehouse")
    preferred_supplier = data.get("preferred_supplier")
    if warehouse is not None:
        ProcurementAssertions.assert_tenant(actor, warehouse.tenant_id)
    if preferred_supplier is not None:
        ProcurementAssertions.assert_tenant(actor, preferred_supplier.tenant_id)

    reference = data.get("reference") or issue_sequence_number(tenant=tenant, scope="purchase_request")
    if not reference:
        raise ProcurementValidationError("Unable to issue a purchase request reference.")

    lines_payload = data.get("lines") or []
    if not lines_payload:
        raise ProcurementValidationError("At least one purchase request line is required.")

    purchase_request = PurchaseRequest.objects.create(
        tenant=tenant,
        reference=reference,
        title=data.get("title", ""),
        status=PurchaseRequestStatus.DRAFT,
        requested_by=data.get("requested_by") or actor.user,
        warehouse=warehouse,
        preferred_supplier=preferred_supplier,
        currency=data.get("currency", "") or "",
        notes=data.get("notes", "") or "",
        external_reference=data.get("external_reference", "") or "",
        created_by=actor.user,
        updated_by=actor.user,
    )

    _write_lines(actor=actor, tenant=tenant, purchase_request=purchase_request, lines=lines_payload)

    ProcurementAudit.record_request(request_obj=purchase_request, actor=actor, tenant=tenant, event_code=ProcurementEvent.REQUEST_CREATED)
    return purchase_request


def _write_lines(*, actor, tenant, purchase_request, lines):
    seen_positions = set()
    for index, payload in enumerate(lines, start=1):
        position = payload.get("position", index)
        if position in seen_positions:
            raise ProcurementValidationError("Purchase request line positions must be unique.", details={"position": position})
        seen_positions.add(position)

        quantity = payload.get("quantity")
        estimated_unit_price = payload.get("estimated_unit_price", 0)
        validate_order_line_quantity(quantity)
        validate_order_line_unit_price(estimated_unit_price)

        product = payload.get("product")
        if product is not None:
            ProcurementAssertions.assert_tenant(actor, product.tenant_id)

        line_total = (quantity or 0) * (estimated_unit_price or 0)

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