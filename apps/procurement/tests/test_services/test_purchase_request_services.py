import pytest
from decimal import Decimal
from apps.accounts.exceptions import PermissionDeniedError
from apps.procurement.constants import PurchaseRequestStatus
from apps.procurement.exceptions import (
    ProcurementPermissionDenied,
    ProcurementValidationError,
    PurchaseRequestNotFoundError,
    PurchaseRequestStateTransitionError,
)
from apps.procurement.models import PurchaseRequest, PurchaseRequestLine
from apps.procurement.services.purchase_request import (
    cancel_purchase_request,
    create_purchase_request,
    get_purchase_request,
    list_purchase_requests,
    submit_purchase_request,
    update_purchase_request,
)


pytestmark = pytest.mark.django_db


def _line_payload(product, quantity="5.0000", price="100.0000"):
    return {
        "product": product,
        "product_sku": product.sku,
        "product_name": product.name,
        "unit_of_measure": "PCS",
        "quantity": Decimal(quantity),
        "estimated_unit_price": Decimal(price),
        "position": 1,
    }


def test_create_purchase_request_success(actor, tenant, warehouse, supplier, product):
    result = create_purchase_request(
        actor=actor,
        tenant=tenant,
        data={
            "title": "Initial Request",
            "warehouse": warehouse,
            "preferred_supplier": supplier,
            "currency": "KES",
            "lines": [_line_payload(product)],
        },
    )
    assert result.pk is not None
    assert result.tenant_id == tenant.pk
    assert result.status == PurchaseRequestStatus.DRAFT
    assert result.lines.count() == 1
    line = result.lines.first()
    assert line.quantity == Decimal("5.0000")
    assert line.line_total == Decimal("500.0000")


def test_create_purchase_request_requires_lines(actor, tenant, warehouse):
    with pytest.raises(ProcurementValidationError):
        create_purchase_request(actor=actor, tenant=tenant, data={"title": "No Lines", "warehouse": warehouse, "lines": []})


def test_create_purchase_request_rejects_duplicate_positions(actor, tenant, warehouse, product):
    payload = _line_payload(product)
    payload2 = _line_payload(product)
    with pytest.raises(ProcurementValidationError):
        create_purchase_request(
            actor=actor,
            tenant=tenant,
            data={"title": "Dupes", "warehouse": warehouse, "lines": [payload, payload2]},
        )


def test_create_purchase_request_rejects_cross_tenant_product(actor, tenant, other_product):
    with pytest.raises(Exception):
        create_purchase_request(
            actor=actor,
            tenant=tenant,
            data={"title": "Bad", "lines": [_line_payload(other_product)]},
        )


def test_create_purchase_request_requires_permission(actor, tenant, warehouse, product):
    from apps.accounts.access.actor import Actor
    from apps.accounts.exceptions import PermissionDeniedError
    weak_actor = Actor(
        user_id=actor.user_id,
        tenant_id=str(tenant.pk),
        membership_id=actor.membership_id,
        email="weak@test.local",
        user_type="",
        permission_codes=frozenset(),
        is_tenant_owner=False,
        is_tenant_admin=False,
    )
    with pytest.raises((ProcurementPermissionDenied, PermissionDeniedError)):
        create_purchase_request(actor=weak_actor, tenant=tenant, data={"title": "x", "lines": [_line_payload(product)], "warehouse": warehouse})


def test_update_purchase_request_success(actor, tenant, purchase_request):
    result = update_purchase_request(
        actor=actor,
        purchase_request=purchase_request,
        data={"title": "Updated Title", "notes": "New notes"},
    )
    assert result.title == "Updated Title"
    assert result.notes == "New notes"


def test_update_purchase_request_rejects_non_draft(actor, purchase_request):
    purchase_request.mark_submitted(by=None)
    purchase_request.save()
    with pytest.raises(ProcurementPermissionDenied):
        update_purchase_request(actor=actor, purchase_request=purchase_request, data={"title": "X"})


def test_update_purchase_request_rewrites_lines(actor, tenant, purchase_request, product):
    new_line = {
        "product": product,
        "product_sku": product.sku,
        "product_name": product.name,
        "unit_of_measure": "PCS",
        "quantity": Decimal("3.0000"),
        "estimated_unit_price": Decimal("200.0000"),
        "position": 1,
    }
    result = update_purchase_request(actor=actor, purchase_request=purchase_request, data={"lines": [new_line]})
    active_lines = list(result.lines.active())
    assert len(active_lines) == 1
    line = active_lines[0]
    assert line.quantity == Decimal("3.0000")
    assert line.line_total == Decimal("600.0000")


def test_submit_purchase_request_success(actor, purchase_request):
    result = submit_purchase_request(actor=actor, purchase_request=purchase_request)
    assert result.status == PurchaseRequestStatus.SUBMITTED
    assert result.submitted_at is not None


def test_submit_purchase_request_without_lines_fails(actor, tenant, warehouse):
    pr = PurchaseRequest.objects.create(
        tenant=tenant,
        reference="PR-EMPTY-0001",
        title="Empty",
        status=PurchaseRequestStatus.DRAFT,
        warehouse=warehouse,
        currency="KES",
    )
    with pytest.raises(ProcurementValidationError):
        submit_purchase_request(actor=actor, purchase_request=pr)


def test_submit_purchase_request_twice_fails(actor, purchase_request):
    submit_purchase_request(actor=actor, purchase_request=purchase_request)
    with pytest.raises(ProcurementPermissionDenied):
        submit_purchase_request(actor=actor, purchase_request=purchase_request)


def test_cancel_purchase_request_success(actor, purchase_request):
    result = cancel_purchase_request(actor=actor, purchase_request=purchase_request, reason="No longer needed")
    assert result.status == PurchaseRequestStatus.CANCELLED
    assert result.cancelled_at is not None


def test_cancel_purchase_request_requires_reason(actor, purchase_request):
    with pytest.raises(Exception):
        cancel_purchase_request(actor=actor, purchase_request=purchase_request, reason="")


def test_cancel_purchase_request_from_cancelled_fails(actor, purchase_request):
    cancel_purchase_request(actor=actor, purchase_request=purchase_request, reason="first")
    with pytest.raises(PurchaseRequestStateTransitionError):
        cancel_purchase_request(actor=actor, purchase_request=purchase_request, reason="again")


def test_get_purchase_request_success(actor, tenant, purchase_request):
    result = get_purchase_request(actor=actor, tenant=tenant, request_id=purchase_request.pk)
    assert result.pk == purchase_request.pk


def test_get_purchase_request_missing(actor, tenant):
    import uuid
    with pytest.raises(PurchaseRequestNotFoundError):
        get_purchase_request(actor=actor, tenant=tenant, request_id=uuid.uuid4())


def test_get_purchase_request_cross_tenant_fails(actor, other_tenant):
    from apps.accounts.exceptions import PermissionDeniedError
    with pytest.raises((PurchaseRequestNotFoundError, PermissionDeniedError)):
        get_purchase_request(actor=actor, tenant=other_tenant, request_id=1)


def test_list_purchase_requests_scopes_to_tenant(actor, tenant, purchase_request):
    qs = list_purchase_requests(actor=actor, tenant=tenant)
    assert qs.count() == 1


def test_list_purchase_requests_filters_status(actor, tenant, purchase_request):
    qs = list_purchase_requests(actor=actor, tenant=tenant, filters={"status": PurchaseRequestStatus.DRAFT})
    assert qs.count() == 1
    qs = list_purchase_requests(actor=actor, tenant=tenant, filters={"status": PurchaseRequestStatus.SUBMITTED})
    assert qs.count() == 0


def test_list_purchase_requests_filters_search(actor, tenant, purchase_request):
    qs = list_purchase_requests(actor=actor, tenant=tenant, filters={"search": "Test"})
    assert qs.count() == 1
    qs = list_purchase_requests(actor=actor, tenant=tenant, filters={"search": "nonexistent"})
    assert qs.count() == 0