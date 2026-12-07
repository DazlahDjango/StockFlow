from apps.procurement.access.assertions import ProcurementAssertions
from apps.procurement.exceptions import GoodsReceiptNotFoundError
from apps.procurement.models import GoodsReceipt


def get_goods_receipt(*, actor, tenant, receipt_id):
    ProcurementAssertions.assert_policy(actor, "procurement.receipt.view")
    ProcurementAssertions.assert_tenant(actor, tenant.pk)
    receipt = GoodsReceipt.objects.active().filter(tenant=tenant, pk=receipt_id).first()
    if receipt is None:
        raise GoodsReceiptNotFoundError("Goods receipt not found.", details={"receipt_id": str(receipt_id)})
    ProcurementAssertions.assert_receipt_in_tenant(actor, receipt)
    return receipt


def list_goods_receipts(*, actor, tenant, filters=None):
    ProcurementAssertions.assert_policy(actor, "procurement.receipt.view")
    ProcurementAssertions.assert_tenant(actor, tenant.pk)
    filters = filters or {}
    qs = GoodsReceipt.objects.active().filter(tenant=tenant)
    status = filters.get("status")
    if status:
        qs = qs.for_status(status)
    order_id = filters.get("purchase_order_id")
    if order_id:
        qs = qs.for_order(order_id)
    warehouse_id = filters.get("warehouse_id")
    if warehouse_id:
        qs = qs.for_warehouse(warehouse_id)
    supplier_id = filters.get("supplier_id")
    if supplier_id:
        qs = qs.for_supplier(supplier_id)
    tracking = filters.get("tracking_number")
    if tracking:
        qs = qs.by_tracking_number(tracking)
    search_term = filters.get("search")
    if search_term:
        qs = qs.search(search_term)
    return qs.order_by_created()