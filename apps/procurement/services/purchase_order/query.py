from apps.procurement.access.assertions import ProcurementAssertions
from apps.procurement.exceptions import PurchaseOrderNotFoundError
from apps.procurement.models import PurchaseOrder


def get_purchase_order(*, actor, tenant, order_id):
    ProcurementAssertions.assert_policy(actor, "procurement.order.view")
    ProcurementAssertions.assert_tenant(actor, tenant.pk)
    order = PurchaseOrder.objects.active().filter(tenant=tenant, pk=order_id).first()
    if order is None:
        raise PurchaseOrderNotFoundError("Purchase order not found.", details={"order_id": str(order_id)})
    ProcurementAssertions.assert_order_in_tenant(actor, order)
    return order


def list_purchase_orders(*, actor, tenant, filters=None):
    ProcurementAssertions.assert_policy(actor, "procurement.order.view")
    ProcurementAssertions.assert_tenant(actor, tenant.pk)
    filters = filters or {}
    qs = PurchaseOrder.objects.active().filter(tenant=tenant)
    status = filters.get("status")
    if status:
        qs = qs.for_status(status)
    supplier_id = filters.get("supplier_id")
    if supplier_id:
        qs = qs.for_supplier(supplier_id)
    warehouse_id = filters.get("destination_warehouse_id")
    if warehouse_id:
        qs = qs.for_warehouse(warehouse_id)
    priorities = filters.get("priority")
    if priorities:
        qs = qs.by_priority(*priorities)
    search_term = filters.get("search")
    if search_term:
        qs = qs.search(search_term)
    return qs.order_by_created()