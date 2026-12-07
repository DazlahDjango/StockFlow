from apps.procurement.access.assertions import ProcurementAssertions
from apps.procurement.exceptions import PurchaseRequestNotFoundError
from apps.procurement.models import PurchaseRequest


def get_purchase_request(*, actor, tenant, request_id):
    ProcurementAssertions.assert_policy(actor, "procurement.request.view")
    ProcurementAssertions.assert_tenant(actor, tenant.pk)
    purchase_request = PurchaseRequest.objects.active().filter(tenant=tenant, pk=request_id).first()
    if purchase_request is None:
        raise PurchaseRequestNotFoundError("Purchase request not found.", details={"request_id": str(request_id)})
    ProcurementAssertions.assert_request_in_tenant(actor, purchase_request)
    return purchase_request


def list_purchase_requests(*, actor, tenant, filters=None):
    ProcurementAssertions.assert_policy(actor, "procurement.request.view")
    ProcurementAssertions.assert_tenant(actor, tenant.pk)
    filters = filters or {}
    qs = PurchaseRequest.objects.active().filter(tenant=tenant)
    status = filters.get("status")
    if status:
        qs = qs.for_status(status)
    warehouse_id = filters.get("warehouse_id")
    if warehouse_id:
        qs = qs.for_warehouse(warehouse_id)
    supplier_id = filters.get("preferred_supplier_id")
    if supplier_id:
        qs = qs.for_supplier(supplier_id)
    requester = filters.get("requested_by")
    if requester is not None:
        qs = qs.for_requester(requester)
    search_term = filters.get("search")
    if search_term:
        qs = qs.search(search_term)
    return qs.order_by_created()