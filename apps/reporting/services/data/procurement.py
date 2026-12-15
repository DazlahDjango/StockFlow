# apps/reporting/services/data/procurement.py
from datetime import timedelta
from decimal import Decimal

from django.db.models import Count, DecimalField, F, Q, Sum
from django.db.models.functions import Coalesce, TruncDay, TruncHour
from django.utils import timezone

from apps.reporting.services.data._common import date_bounds, tenant_or_none

__all__ = [
    "get_purchase_requests", "get_purchase_requests_by_status", "get_purchase_requests_by_warehouse",
    "get_draft_purchase_requests", "get_submitted_purchase_requests", "get_approved_purchase_requests",
    "get_rejected_purchase_requests", "get_cancelled_purchase_requests", "get_converted_purchase_requests",
    "get_purchase_requests_pending_conversion", "get_purchase_requests_without_supplier",
    "get_purchase_requests_without_warehouse", "get_recent_purchase_requests", "get_purchase_requests_summary",
    "get_purchase_request_lines", "get_purchase_request_lines_by_product", "get_top_requested_products",
    "get_purchase_orders", "get_purchase_orders_by_status", "get_purchase_orders_by_priority",
    "get_purchase_orders_by_supplier", "get_purchase_orders_by_warehouse", "get_draft_purchase_orders",
    "get_pending_approval_purchase_orders", "get_approved_purchase_orders", "get_rejected_purchase_orders",
    "get_partially_received_purchase_orders", "get_fully_received_purchase_orders", "get_open_purchase_orders",
    "get_overdue_purchase_orders", "get_purchase_orders_due_within", "get_purchase_orders_without_delivery_date",
    "get_purchase_orders_with_receipts", "get_purchase_orders_without_receipts",
    "get_purchase_orders_with_supplier_reference", "get_recent_purchase_orders", "get_purchase_orders_summary",
    "get_purchase_orders_value_by_currency", "get_purchase_orders_value_by_supplier",
    "get_purchase_orders_value_by_status", "get_purchase_orders_lead_time", "get_purchase_order_lines",
    "get_purchase_order_lines_by_product", "get_purchase_order_lines_outstanding",
    "get_purchase_order_lines_fully_received", "get_purchase_order_lines_partially_received",
    "get_top_ordered_products", "get_outstanding_quantity_by_product",
    "get_goods_receipts", "get_goods_receipts_by_status", "get_goods_receipts_by_order",
    "get_goods_receipts_by_supplier", "get_goods_receipts_by_warehouse", "get_draft_goods_receipts",
    "get_posted_goods_receipts", "get_partially_posted_goods_receipts", "get_cancelled_goods_receipts",
    "get_reversed_goods_receipts", "get_unposted_goods_receipts", "get_recent_goods_receipts",
    "get_goods_receipts_summary", "get_goods_receipt_lines", "get_goods_receipt_lines_by_product",
    "get_goods_receipt_lines_by_status", "get_receipt_quantity_by_product", "get_receipt_quantity_by_order",
    "get_receipt_quantity_by_supplier", "get_receipt_quantity_by_warehouse",
    "get_goods_receipts_reconciliation_summary",
    "get_approvals", "get_approvals_by_status", "get_approvals_by_target_type",
    "get_approvals_for_request", "get_approvals_for_order", "get_approvals_for_target",
    "get_pending_approvals", "get_approved_approvals", "get_rejected_approvals", "get_escalated_approvals",
    "get_withdrawn_approvals", "get_expired_approvals", "get_overdue_approvals",
    "get_approvals_due_within", "get_approvals_assigned_to", "get_approvals_by_required_role",
    "get_approvals_without_assignee", "get_recent_approvals", "get_approvals_summary",
    "get_approval_decisions_by_user", "get_approval_throughput",
    "get_sequences", "get_sequences_by_scope", "get_active_sequences", "get_inactive_sequences",
    "get_sequences_by_reset_policy", "get_sequences_for_scope", "get_default_sequences",
    "get_custom_sequences", "get_sequences_summary", "get_sequence_usage", "get_sequence_next_values",
    "get_supplier_references", "get_supplier_references_by_status", "get_supplier_references_by_order",
    "get_supplier_references_by_supplier", "get_active_supplier_references",
    "get_fulfilled_supplier_references", "get_cancelled_supplier_references",
    "get_duplicate_supplier_references", "get_recent_supplier_references", "get_supplier_references_summary",
    "get_procurement_overview", "get_procurement_pipeline", "get_procurement_health",
    "get_procurement_activity", "get_procurement_dashboard_data",
    "get_purchase_requests_trend", "get_purchase_orders_trend", "get_goods_receipts_trend",
    "get_purchase_orders_value_trend", "get_supplier_lead_time", "get_supplier_fulfillment_rate",
    "get_supplier_performance_summary", "get_warehouse_throughput", "get_product_procurement_frequency",
    "get_outstanding_quantity_summary", "get_procurement_cycle_time", "get_approval_cycle_time",
    "get_procurement_bottlenecks",
]


def _warehouse_ids(scope):
    raw = getattr(scope, "warehouse_ids", None)
    if raw is None:
        return None
    return list(raw)


def _request_qs(scope):
    from apps.procurement.models import PurchaseRequest
    tenant = tenant_or_none(scope)
    if tenant is None:
        return PurchaseRequest.objects.none()
    qs = PurchaseRequest.objects.for_tenant(tenant).active()
    ids = _warehouse_ids(scope)
    if ids is not None:
        if not ids:
            return qs.none()
        qs = qs.filter(warehouse_id__in=ids)
    return qs


def _request_line_qs(scope):
    from apps.procurement.models import PurchaseRequestLine
    tenant = tenant_or_none(scope)
    if tenant is None:
        return PurchaseRequestLine.objects.none()
    qs = PurchaseRequestLine.objects.for_tenant(tenant).active()
    ids = _warehouse_ids(scope)
    if ids is not None:
        if not ids:
            return qs.none()
        qs = qs.filter(purchase_request__warehouse_id__in=ids)
    return qs


def _order_qs(scope):
    from apps.procurement.models import PurchaseOrder
    tenant = tenant_or_none(scope)
    if tenant is None:
        return PurchaseOrder.objects.none()
    qs = PurchaseOrder.objects.for_tenant(tenant).active()
    ids = _warehouse_ids(scope)
    if ids is not None:
        if not ids:
            return qs.none()
        qs = qs.filter(destination_warehouse_id__in=ids)
    return qs


def _decimal_sum(expression):
    return Coalesce(
        Sum(expression),
        Decimal("0"),
        output_field=DecimalField(max_digits=20, decimal_places=4),
    )


def _order_line_total_value():
    return _decimal_sum("lines__line_total")


def _order_line_qs(scope):
    from apps.procurement.models import PurchaseOrderLine
    tenant = tenant_or_none(scope)
    if tenant is None:
        return PurchaseOrderLine.objects.none()
    qs = PurchaseOrderLine.objects.for_tenant(tenant).active()
    ids = _warehouse_ids(scope)
    if ids is not None:
        if not ids:
            return qs.none()
        qs = qs.filter(purchase_order__destination_warehouse_id__in=ids)
    return qs


def _receipt_qs(scope):
    from apps.procurement.models import GoodsReceipt
    tenant = tenant_or_none(scope)
    if tenant is None:
        return GoodsReceipt.objects.none()
    qs = GoodsReceipt.objects.for_tenant(tenant).active()
    ids = _warehouse_ids(scope)
    if ids is not None:
        if not ids:
            return qs.none()
        qs = qs.filter(warehouse_id__in=ids)
    return qs


def _receipt_line_qs(scope):
    from apps.procurement.models import GoodsReceiptLine
    tenant = tenant_or_none(scope)
    if tenant is None:
        return GoodsReceiptLine.objects.none()
    qs = GoodsReceiptLine.objects.for_tenant(tenant).active()
    ids = _warehouse_ids(scope)
    if ids is not None:
        if not ids:
            return qs.none()
        qs = qs.filter(goods_receipt__warehouse_id__in=ids)
    return qs


def _approval_qs(scope):
    from apps.procurement.models import Approval
    tenant = tenant_or_none(scope)
    if tenant is None:
        return Approval.objects.none()
    return Approval.objects.for_tenant(tenant).active()


def _sequence_qs(scope):
    from apps.procurement.models import Sequence
    tenant = tenant_or_none(scope)
    if tenant is None:
        return Sequence.objects.none()
    return Sequence.objects.for_tenant(tenant).active()


def _supplier_reference_qs(scope):
    from apps.procurement.models import SupplierOrderReference
    tenant = tenant_or_none(scope)
    if tenant is None:
        return SupplierOrderReference.objects.none()
    return SupplierOrderReference.objects.for_tenant(tenant).active()


def get_purchase_requests(scope, *, status=None, warehouse=None, requested_by=None, search=None):
    qs = _request_qs(scope)
    if status: qs = qs.filter(status=status)
    if warehouse: qs = qs.filter(warehouse_id=warehouse)
    if requested_by: qs = qs.filter(requested_by_id=requested_by)
    if search: qs = qs.filter(Q(reference__icontains=search) | Q(title__icontains=search))
    return qs.order_by("-created_at", "id")


def get_purchase_requests_by_status(scope):
    return list(_request_qs(scope).values("status").annotate(count=Count("id")).order_by("status"))


def get_purchase_requests_by_warehouse(scope):
    return list(_request_qs(scope).filter(warehouse__isnull=False).values("warehouse_id", "warehouse__name").annotate(count=Count("id")).order_by("-count"))


def get_draft_purchase_requests(scope):
    return _request_qs(scope).filter(status="draft").order_by("-created_at")


def get_submitted_purchase_requests(scope):
    return _request_qs(scope).filter(status="submitted").order_by("-submitted_at")


def get_approved_purchase_requests(scope):
    return _request_qs(scope).filter(status="approved").order_by("-decided_at")


def get_rejected_purchase_requests(scope):
    return _request_qs(scope).filter(status="rejected").order_by("-decided_at")


def get_cancelled_purchase_requests(scope):
    return _request_qs(scope).filter(status="cancelled").order_by("-cancelled_at")


def get_converted_purchase_requests(scope):
    return _request_qs(scope).filter(status="converted").order_by("-converted_at")


def get_purchase_requests_pending_conversion(scope):
    return _request_qs(scope).filter(status="approved", converted_order__isnull=True).order_by("-decided_at")


def get_purchase_requests_without_supplier(scope):
    return _request_qs(scope).filter(preferred_supplier__isnull=True).order_by("-created_at")


def get_purchase_requests_without_warehouse(scope):
    return _request_qs(scope).filter(warehouse__isnull=True).order_by("-created_at")


def get_recent_purchase_requests(scope, *, days=30):
    start, end = date_bounds(scope, days=days)
    return _request_qs(scope).filter(created_at__gte=start, created_at__lte=end).order_by("-created_at")


def get_purchase_requests_summary(scope, *, days=30):
    start, end = date_bounds(scope, days=days)
    agg = _request_qs(scope).aggregate(
        total=Count("id"),
        draft=Count("id", filter=Q(status="draft")),
        submitted=Count("id", filter=Q(status="submitted")),
        approved=Count("id", filter=Q(status="approved")),
        rejected=Count("id", filter=Q(status="rejected")),
        cancelled=Count("id", filter=Q(status="cancelled")),
        converted=Count("id", filter=Q(status="converted")),
        closed=Count("id", filter=Q(status="closed")),
        pending_conversion=Count("id", filter=Q(status="approved", converted_order__isnull=True)),
        created_last_period=Count("id", filter=Q(created_at__gte=start, created_at__lte=end)),
        converted_last_period=Count("id", filter=Q(status="converted", converted_at__gte=start, converted_at__lte=end)),
    )
    return {k: (v or 0) for k, v in agg.items()}


def get_purchase_request_lines(scope, *, request_id=None, product_id=None):
    qs = _request_line_qs(scope)
    if request_id: qs = qs.filter(purchase_request_id=request_id)
    if product_id: qs = qs.filter(product_id=product_id)
    return qs.order_by("purchase_request_id", "position", "id")


def get_purchase_request_lines_by_product(scope):
    return list(_request_line_qs(scope).values("product_sku", "product_name").annotate(lines=Count("id"), total_quantity=Sum("quantity")).order_by("-total_quantity"))


def get_top_requested_products(scope, *, limit=10, days=30):
    start, end = date_bounds(scope, days=days)
    qs = _request_line_qs(scope).filter(purchase_request__created_at__gte=start, purchase_request__created_at__lte=end)
    return list(qs.values("product_sku", "product_name").annotate(lines=Count("id"), total_quantity=Sum("quantity"), requests=Count("purchase_request_id", distinct=True)).order_by("-total_quantity")[:limit])


def get_purchase_orders(scope, *, status=None, priority=None, supplier=None, search=None):
    qs = _order_qs(scope)
    if status: qs = qs.filter(status=status)
    if priority: qs = qs.filter(priority=priority)
    if supplier: qs = qs.filter(supplier_id=supplier)
    if search: qs = qs.filter(Q(reference__icontains=search) | Q(supplier_reference__icontains=search))
    return qs.order_by("-created_at", "id")


def get_purchase_orders_by_status(scope):
    return list(_order_qs(scope).values("status").annotate(count=Count("id")).order_by("status"))


def get_purchase_orders_by_priority(scope):
    return list(_order_qs(scope).values("priority").annotate(count=Count("id")).order_by("priority"))


def get_purchase_orders_by_supplier(scope):
    return list(_order_qs(scope).values("supplier_id", "supplier__name").annotate(count=Count("id")).order_by("-count"))


def get_purchase_orders_by_warehouse(scope):
    return list(_order_qs(scope).filter(destination_warehouse__isnull=False).values("destination_warehouse_id", "destination_warehouse__name").annotate(count=Count("id")).order_by("-count"))


def get_draft_purchase_orders(scope):
    return _order_qs(scope).filter(status="draft").order_by("-created_at")


def get_pending_approval_purchase_orders(scope):
    return _order_qs(scope).filter(status__in=["submitted", "pending_approval"]).order_by("-submitted_at")


def get_approved_purchase_orders(scope):
    return _order_qs(scope).filter(status="approved").order_by("-approved_at")


def get_rejected_purchase_orders(scope):
    return _order_qs(scope).filter(status="rejected").order_by("-rejected_at")


def get_partially_received_purchase_orders(scope):
    return _order_qs(scope).filter(status="partially_received").order_by("-updated_at")


def get_fully_received_purchase_orders(scope):
    return _order_qs(scope).filter(status="fully_received").order_by("-updated_at")


def get_open_purchase_orders(scope):
    return _order_qs(scope).filter(status__in=["approved", "partially_received"]).order_by("expected_delivery_date")


def get_overdue_purchase_orders(scope, *, today=None):
    today = today or timezone.now().date()
    return _order_qs(scope).filter(expected_delivery_date__lt=today, status__in=["approved", "partially_received"]).order_by("expected_delivery_date")


def get_purchase_orders_due_within(scope, *, days=7, today=None):
    today = today or timezone.now().date()
    cutoff = today + timedelta(days=days)
    return _order_qs(scope).filter(expected_delivery_date__gte=today, expected_delivery_date__lte=cutoff, status__in=["approved", "partially_received"]).order_by("expected_delivery_date")


def get_purchase_orders_without_delivery_date(scope):
    return _order_qs(scope).filter(expected_delivery_date__isnull=True, status__in=["approved", "partially_received"]).order_by("-created_at")


def get_purchase_orders_with_receipts(scope):
    return _order_qs(scope).filter(receipts__isnull=False).distinct().order_by("-created_at")


def get_purchase_orders_without_receipts(scope):
    return _order_qs(scope).filter(receipts__isnull=True, status__in=["approved", "partially_received"]).order_by("expected_delivery_date")


def get_purchase_orders_with_supplier_reference(scope):
    return _order_qs(scope).exclude(supplier_reference="").order_by("-created_at")


def get_recent_purchase_orders(scope, *, days=30):
    start, end = date_bounds(scope, days=days)
    return _order_qs(scope).filter(created_at__gte=start, created_at__lte=end).order_by("-created_at")


def get_purchase_orders_summary(scope, *, days=30):
    start, end = date_bounds(scope, days=days)
    today = timezone.now().date()
    qs = _order_qs(scope)
    agg = qs.aggregate(
        total=Count("id"),
        draft=Count("id", filter=Q(status="draft")),
        submitted=Count("id", filter=Q(status="submitted")),
        pending_approval=Count("id", filter=Q(status="pending_approval")),
        approved=Count("id", filter=Q(status="approved")),
        rejected=Count("id", filter=Q(status="rejected")),
        partially_received=Count("id", filter=Q(status="partially_received")),
        fully_received=Count("id", filter=Q(status="fully_received")),
        closed=Count("id", filter=Q(status="closed")),
        cancelled=Count("id", filter=Q(status="cancelled")),
        overdue=Count("id", filter=Q(expected_delivery_date__lt=today, status__in=["approved", "partially_received"])),
        created_last_period=Count("id", filter=Q(created_at__gte=start, created_at__lte=end)),
    )
    result = {k: (v or 0) for k, v in agg.items()}
    totals = qs.aggregate(total_value=_order_line_total_value())
    result["total_value"] = str(totals["total_value"] or 0)
    return result


def get_purchase_orders_value_by_currency(scope, *, days=30):
    start, end = date_bounds(scope, days=days)
    qs = _order_qs(scope).filter(created_at__gte=start, created_at__lte=end)
    return list(qs.values("currency").annotate(orders=Count("id", distinct=True), total_value=_order_line_total_value()).order_by("-total_value"))


def get_purchase_orders_value_by_supplier(scope, *, days=30, limit=10):
    start, end = date_bounds(scope, days=days)
    qs = _order_qs(scope).filter(created_at__gte=start, created_at__lte=end)
    return list(qs.values("supplier_id", "supplier__name").annotate(orders=Count("id", distinct=True), total_value=_order_line_total_value()).order_by("-total_value")[:limit])


def get_purchase_orders_value_by_status(scope, *, days=30):
    start, end = date_bounds(scope, days=days)
    qs = _order_qs(scope).filter(created_at__gte=start, created_at__lte=end)
    return list(qs.values("status").annotate(orders=Count("id", distinct=True), total_value=_order_line_total_value()).order_by("status"))


def _lead_time_rows(qs):
    rows = []
    for order in qs:
        latest = order.receipts.order_by("-posted_at").first()
        if not latest or not latest.posted_at:
            continue
        lead_hours = (latest.posted_at - order.created_at).total_seconds() / 3600
        approval_hours = (order.approved_at - order.created_at).total_seconds() / 3600 if order.approved_at else None
        rows.append({
            "order_id": str(order.id),
            "reference": order.reference,
            "supplier_id": str(order.supplier_id),
            "created_at": order.created_at.isoformat(),
            "approved_at": order.approved_at.isoformat() if order.approved_at else None,
            "received_at": latest.posted_at.isoformat(),
            "approval_hours": round(approval_hours, 2) if approval_hours is not None else None,
            "lead_hours": round(lead_hours, 2),
        })
    return rows


def get_purchase_orders_lead_time(scope, *, days=90):
    from apps.procurement.constants import PurchaseOrderStatus
    start, end = date_bounds(scope, days=days)
    qs = _order_qs(scope).filter(status=PurchaseOrderStatus.FULLY_RECEIVED, created_at__gte=start, created_at__lte=end, approved_at__isnull=False)
    rows = _lead_time_rows(qs)
    if not rows:
        return {"orders": 0, "avg_lead_hours": 0.0, "avg_approval_hours": 0.0, "rows": []}
    lead_times = [r["lead_hours"] for r in rows]
    approval_times = [r["approval_hours"] for r in rows if r["approval_hours"] is not None]
    return {
        "orders": len(rows),
        "avg_lead_hours": round(sum(lead_times) / len(lead_times), 2),
        "avg_approval_hours": round(sum(approval_times) / len(approval_times), 2) if approval_times else 0.0,
        "rows": rows,
    }


def get_purchase_order_lines(scope, *, order_id=None, product_id=None):
    qs = _order_line_qs(scope)
    if order_id: qs = qs.filter(purchase_order_id=order_id)
    if product_id: qs = qs.filter(product_id=product_id)
    return qs.order_by("purchase_order_id", "position", "id")


def get_purchase_order_lines_by_product(scope):
    return list(_order_line_qs(scope).values("product_sku", "product_name").annotate(lines=Count("id"), total_quantity=Sum("quantity"), total_received=Sum("received_quantity"), total_value=_decimal_sum("line_total")).order_by("-total_quantity"))


def get_purchase_order_lines_outstanding(scope):
    return _order_line_qs(scope).filter(received_quantity__lt=F("quantity")).annotate(outstanding=F("quantity") - F("received_quantity")).order_by("-outstanding")


def get_purchase_order_lines_fully_received(scope):
    return _order_line_qs(scope).filter(received_quantity__gte=F("quantity")).order_by("-updated_at")


def get_purchase_order_lines_partially_received(scope):
    return _order_line_qs(scope).filter(received_quantity__gt=0, received_quantity__lt=F("quantity")).order_by("-updated_at")


def get_top_ordered_products(scope, *, limit=10, days=30):
    start, end = date_bounds(scope, days=days)
    qs = _order_line_qs(scope).filter(purchase_order__created_at__gte=start, purchase_order__created_at__lte=end)
    return list(qs.values("product_sku", "product_name").annotate(lines=Count("id"), total_quantity=Sum("quantity"), total_value=_decimal_sum("line_total"), orders=Count("purchase_order_id", distinct=True)).order_by("-total_quantity")[:limit])


def get_outstanding_quantity_by_product(scope):
    return list(_order_line_qs(scope).filter(received_quantity__lt=F("quantity")).values("product_sku", "product_name").annotate(lines=Count("id"), total_outstanding=_decimal_sum(F("quantity") - F("received_quantity"))).order_by("-total_outstanding"))


def get_goods_receipts(scope, *, status=None, order_id=None, supplier=None, search=None):
    qs = _receipt_qs(scope)
    if status: qs = qs.filter(status=status)
    if order_id: qs = qs.filter(purchase_order_id=order_id)
    if supplier: qs = qs.filter(supplier_id=supplier)
    if search: qs = qs.filter(Q(reference__icontains=search) | Q(tracking_number__icontains=search))
    return qs.order_by("-created_at", "id")


def get_goods_receipts_by_status(scope):
    return list(_receipt_qs(scope).values("status").annotate(count=Count("id")).order_by("status"))


def get_goods_receipts_by_order(scope):
    return list(_receipt_qs(scope).values("purchase_order_id", "purchase_order__reference").annotate(count=Count("id")).order_by("-count"))


def get_goods_receipts_by_supplier(scope):
    return list(_receipt_qs(scope).values("supplier_id", "supplier__name").annotate(count=Count("id")).order_by("-count"))


def get_goods_receipts_by_warehouse(scope):
    return list(_receipt_qs(scope).values("warehouse_id", "warehouse__name").annotate(count=Count("id")).order_by("-count"))


def get_draft_goods_receipts(scope):
    return _receipt_qs(scope).filter(status="draft").order_by("-created_at")


def get_posted_goods_receipts(scope):
    return _receipt_qs(scope).filter(status="posted").order_by("-posted_at")


def get_partially_posted_goods_receipts(scope):
    return _receipt_qs(scope).filter(status="partially_posted").order_by("-updated_at")


def get_cancelled_goods_receipts(scope):
    return _receipt_qs(scope).filter(status="cancelled").order_by("-cancelled_at")


def get_reversed_goods_receipts(scope):
    return _receipt_qs(scope).filter(status="reversed").order_by("-reversed_at")


def get_unposted_goods_receipts(scope):
    return _receipt_qs(scope).filter(status__in=["draft", "partially_posted"]).order_by("-created_at")


def get_recent_goods_receipts(scope, *, days=30):
    start, end = date_bounds(scope, days=days)
    return _receipt_qs(scope).filter(created_at__gte=start, created_at__lte=end).order_by("-created_at")


def get_goods_receipts_summary(scope, *, days=30):
    start, end = date_bounds(scope, days=days)
    qs = _receipt_qs(scope)
    agg = qs.aggregate(
        total=Count("id"),
        draft=Count("id", filter=Q(status="draft")),
        posted=Count("id", filter=Q(status="posted")),
        partially_posted=Count("id", filter=Q(status="partially_posted")),
        cancelled=Count("id", filter=Q(status="cancelled")),
        reversed=Count("id", filter=Q(status="reversed")),
        created_last_period=Count("id", filter=Q(created_at__gte=start, created_at__lte=end)),
        posted_last_period=Count("id", filter=Q(status="posted", posted_at__gte=start, posted_at__lte=end)),
    )
    result = {k: (v or 0) for k, v in agg.items()}
    totals = qs.aggregate(total_quantity=_decimal_sum("lines__quantity"))
    result["total_quantity"] = str(totals["total_quantity"] or 0)
    return result


def get_goods_receipt_lines(scope, *, receipt_id=None, order_line_id=None, status=None):
    qs = _receipt_line_qs(scope)
    if receipt_id: qs = qs.filter(goods_receipt_id=receipt_id)
    if order_line_id: qs = qs.filter(purchase_order_line_id=order_line_id)
    if status: qs = qs.filter(status=status)
    return qs.order_by("goods_receipt_id", "position", "id")


def get_goods_receipt_lines_by_product(scope):
    return list(_receipt_line_qs(scope).values("product_sku", "product_name").annotate(lines=Count("id"), total_quantity=Sum("quantity")).order_by("-total_quantity"))


def get_goods_receipt_lines_by_status(scope):
    return list(_receipt_line_qs(scope).values("status").annotate(count=Count("id"), total_quantity=Sum("quantity")).order_by("status"))


def _posted_receipt_lines(scope, days):
    start, end = date_bounds(scope, days=days)
    return _receipt_line_qs(scope).filter(goods_receipt__posted_at__gte=start, goods_receipt__posted_at__lte=end, status="posted")


def get_receipt_quantity_by_product(scope, *, days=30):
    return list(_posted_receipt_lines(scope, days).values("product_sku", "product_name").annotate(receipts=Count("goods_receipt_id", distinct=True), total_quantity=Sum("quantity")).order_by("-total_quantity"))


def get_receipt_quantity_by_order(scope, *, days=30):
    return list(_posted_receipt_lines(scope, days).values("goods_receipt__purchase_order_id", "goods_receipt__purchase_order__reference").annotate(receipts=Count("goods_receipt_id", distinct=True), total_quantity=Sum("quantity")).order_by("-total_quantity"))


def get_receipt_quantity_by_supplier(scope, *, days=30):
    return list(_posted_receipt_lines(scope, days).values("goods_receipt__supplier_id", "goods_receipt__supplier__name").annotate(receipts=Count("goods_receipt_id", distinct=True), total_quantity=Sum("quantity")).order_by("-total_quantity"))


def get_receipt_quantity_by_warehouse(scope, *, days=30):
    return list(_posted_receipt_lines(scope, days).values("goods_receipt__warehouse_id", "goods_receipt__warehouse__name").annotate(receipts=Count("goods_receipt_id", distinct=True), total_quantity=Sum("quantity")).order_by("-total_quantity"))


def get_goods_receipts_reconciliation_summary(scope, *, days=30):
    start, end = date_bounds(scope, days=days)
    qs = _receipt_line_qs(scope).filter(goods_receipt__created_at__gte=start, goods_receipt__created_at__lte=end)
    return list(qs.values("status").annotate(lines=Count("id"), total_quantity=Sum("quantity")).order_by("status"))


def get_approvals(scope, *, status=None, target_type=None, assigned_to=None, required_role=None):
    qs = _approval_qs(scope)
    if status: qs = qs.filter(status=status)
    if target_type: qs = qs.filter(target_type=target_type)
    if assigned_to: qs = qs.filter(assigned_to_id=assigned_to)
    if required_role: qs = qs.filter(required_role=required_role)
    return qs.order_by("-created_at", "id")


def get_approvals_by_status(scope):
    return list(_approval_qs(scope).values("status").annotate(count=Count("id")).order_by("status"))


def get_approvals_by_target_type(scope):
    return list(_approval_qs(scope).values("target_type").annotate(count=Count("id")).order_by("target_type"))


def get_approvals_for_request(scope, *, request_id):
    return _approval_qs(scope).filter(target_type="purchase_request", target_id=str(request_id)).order_by("step_order")


def get_approvals_for_order(scope, *, order_id):
    return _approval_qs(scope).filter(target_type="purchase_order", target_id=str(order_id)).order_by("step_order")


def get_approvals_for_target(scope, *, target_type, target_id):
    return _approval_qs(scope).filter(target_type=target_type, target_id=str(target_id)).order_by("step_order")


def get_pending_approvals(scope):
    return _approval_qs(scope).filter(status="pending").order_by("due_at", "created_at")


def get_approved_approvals(scope):
    return _approval_qs(scope).filter(status="approved").order_by("-decided_at")


def get_rejected_approvals(scope):
    return _approval_qs(scope).filter(status="rejected").order_by("-decided_at")


def get_escalated_approvals(scope):
    return _approval_qs(scope).filter(status="escalated").order_by("-updated_at")


def get_withdrawn_approvals(scope):
    return _approval_qs(scope).filter(status="withdrawn").order_by("-updated_at")


def get_expired_approvals(scope):
    return _approval_qs(scope).filter(status="expired").order_by("-updated_at")


def get_overdue_approvals(scope, *, now=None):
    now = now or timezone.now()
    return _approval_qs(scope).filter(status="pending", due_at__lt=now).order_by("due_at")


def get_approvals_due_within(scope, *, hours=24, now=None):
    now = now or timezone.now()
    cutoff = now + timedelta(hours=hours)
    return _approval_qs(scope).filter(status="pending", due_at__gte=now, due_at__lte=cutoff).order_by("due_at")


def get_approvals_assigned_to(scope, *, user_id):
    return _approval_qs(scope).filter(assigned_to_id=user_id).order_by("-created_at")


def get_approvals_by_required_role(scope, *, role):
    return _approval_qs(scope).filter(required_role=role).order_by("-created_at")


def get_approvals_without_assignee(scope):
    return _approval_qs(scope).filter(assigned_to__isnull=True, status="pending").order_by("due_at")


def get_recent_approvals(scope, *, days=30):
    start, end = date_bounds(scope, days=days)
    return _approval_qs(scope).filter(created_at__gte=start, created_at__lte=end).order_by("-created_at")


def get_approvals_summary(scope, *, days=30):
    start, end = date_bounds(scope, days=days)
    now = timezone.now()
    qs = _approval_qs(scope)
    agg = qs.aggregate(
        total=Count("id"),
        pending=Count("id", filter=Q(status="pending")),
        approved=Count("id", filter=Q(status="approved")),
        rejected=Count("id", filter=Q(status="rejected")),
        escalated=Count("id", filter=Q(status="escalated")),
        withdrawn=Count("id", filter=Q(status="withdrawn")),
        expired=Count("id", filter=Q(status="expired")),
        overdue=Count("id", filter=Q(status="pending", due_at__lt=now)),
        created_last_period=Count("id", filter=Q(created_at__gte=start, created_at__lte=end)),
        decided_last_period=Count("id", filter=Q(decided_at__gte=start, decided_at__lte=end)),
    )
    result = {k: (v or 0) for k, v in agg.items()}
    decided = result["approved"] + result["rejected"]
    result["decision_rate_pct"] = round((decided / result["total"]) * 100, 2) if result["total"] else 0.0
    return result


def get_approval_decisions_by_user(scope, *, days=30):
    start, end = date_bounds(scope, days=days)
    qs = _approval_qs(scope).filter(decided_by__isnull=False, decided_at__gte=start, decided_at__lte=end)
    return list(qs.values("decided_by_id", "decided_by__email", "decision").annotate(count=Count("id")).order_by("-count"))


def get_approval_throughput(scope, *, days=30):
    start, end = date_bounds(scope, days=days)
    qs = _approval_qs(scope).filter(decided_at__gte=start, decided_at__lte=end, decided_at__isnull=False)
    return list(qs.annotate(bucket=TruncDay("decided_at")).values("bucket").annotate(decisions=Count("id")).order_by("bucket"))


def get_sequences(scope, *, scope_type=None, is_active=None, search=None):
    qs = _sequence_qs(scope)
    if scope_type: qs = qs.filter(scope=scope_type)
    if is_active is not None: qs = qs.filter(is_active=is_active)
    if search: qs = qs.filter(Q(name__icontains=search) | Q(prefix__icontains=search))
    return qs.order_by("scope", "name")


def get_sequences_by_scope(scope):
    return list(_sequence_qs(scope).values("scope").annotate(count=Count("id"), active=Count("id", filter=Q(is_active=True))).order_by("scope"))


def get_active_sequences(scope):
    return _sequence_qs(scope).filter(is_active=True).order_by("scope", "name")


def get_inactive_sequences(scope):
    return _sequence_qs(scope).filter(is_active=False).order_by("scope", "name")


def get_sequences_by_reset_policy(scope):
    return list(_sequence_qs(scope).values("reset_policy").annotate(count=Count("id")).order_by("reset_policy"))


def get_sequences_for_scope(scope, *, scope_type):
    return _sequence_qs(scope).filter(scope=scope_type).order_by("name")


def get_default_sequences(scope):
    return _sequence_qs(scope).filter(name__startswith="default_").order_by("scope", "name")


def get_custom_sequences(scope):
    return _sequence_qs(scope).exclude(name__startswith="default_").order_by("scope", "name")


def get_sequences_summary(scope):
    qs = _sequence_qs(scope)
    return {
        "total": qs.count(),
        "active": qs.filter(is_active=True).count(),
        "inactive": qs.filter(is_active=False).count(),
        "by_scope": get_sequences_by_scope(scope),
        "by_reset_policy": get_sequences_by_reset_policy(scope),
    }


def get_sequence_usage(scope):
    return [
        {
            "sequence_id": str(seq.id),
            "name": seq.name,
            "scope": seq.scope,
            "prefix": seq.prefix,
            "next_value": seq.next_value,
            "padding": seq.padding,
            "step": seq.step,
            "is_active": seq.is_active,
            "next_reference": f"{seq.prefix}-{str(seq.next_value).zfill(seq.padding)}",
            "last_reset_at": seq.last_reset_at.isoformat() if seq.last_reset_at else None,
        }
        for seq in _sequence_qs(scope).order_by("scope", "name")
    ]


def get_sequence_next_values(scope):
    return [
        {"name": seq.name, "scope": seq.scope, "next_reference": f"{seq.prefix}-{str(seq.next_value).zfill(seq.padding)}"}
        for seq in _sequence_qs(scope).filter(is_active=True).order_by("scope", "name")
    ]


def get_supplier_references(scope, *, status=None, order_id=None, supplier=None, search=None):
    qs = _supplier_reference_qs(scope)
    if status: qs = qs.filter(status=status)
    if order_id: qs = qs.filter(purchase_order_id=order_id)
    if supplier: qs = qs.filter(supplier_id=supplier)
    if search: qs = qs.filter(Q(reference__icontains=search) | Q(notes__icontains=search))
    return qs.order_by("-created_at", "id")


def get_supplier_references_by_status(scope):
    return list(_supplier_reference_qs(scope).values("status").annotate(count=Count("id")).order_by("status"))


def get_supplier_references_by_order(scope):
    return list(_supplier_reference_qs(scope).values("purchase_order_id", "purchase_order__reference").annotate(count=Count("id")).order_by("-count"))


def get_supplier_references_by_supplier(scope):
    return list(_supplier_reference_qs(scope).values("supplier_id", "supplier__name").annotate(count=Count("id")).order_by("-count"))


def get_active_supplier_references(scope):
    return _supplier_reference_qs(scope).filter(status="active").order_by("-created_at")


def get_fulfilled_supplier_references(scope):
    return _supplier_reference_qs(scope).filter(status="fulfilled").order_by("-updated_at")


def get_cancelled_supplier_references(scope):
    return _supplier_reference_qs(scope).filter(status="cancelled").order_by("-updated_at")


def get_duplicate_supplier_references(scope):
    return list(_supplier_reference_qs(scope).values("tenant_id", "supplier_id", "reference").annotate(count=Count("id")).filter(count__gt=1))


def get_recent_supplier_references(scope, *, days=30):
    start, end = date_bounds(scope, days=days)
    return _supplier_reference_qs(scope).filter(created_at__gte=start, created_at__lte=end).order_by("-created_at")


def get_supplier_references_summary(scope, *, days=30):
    start, end = date_bounds(scope, days=days)
    agg = _supplier_reference_qs(scope).aggregate(
        total=Count("id"),
        active=Count("id", filter=Q(status="active")),
        fulfilled=Count("id", filter=Q(status="fulfilled")),
        cancelled=Count("id", filter=Q(status="cancelled")),
        created_last_period=Count("id", filter=Q(created_at__gte=start, created_at__lte=end)),
        fulfilled_last_period=Count("id", filter=Q(status="fulfilled", updated_at__gte=start, updated_at__lte=end)),
    )
    return {k: (v or 0) for k, v in agg.items()}


def get_procurement_overview(scope, *, days=30):
    return {
        "requests": get_purchase_requests_summary(scope, days=days),
        "orders": get_purchase_orders_summary(scope, days=days),
        "receipts": get_goods_receipts_summary(scope, days=days),
        "approvals": get_approvals_summary(scope, days=days),
        "sequences": get_sequences_summary(scope),
        "supplier_references": get_supplier_references_summary(scope, days=days),
    }


def get_procurement_pipeline(scope):
    request_qs = _request_qs(scope)
    order_qs = _order_qs(scope)
    receipt_qs = _receipt_qs(scope)
    req_agg = request_qs.aggregate(
        total=Count("id"),
        draft=Count("id", filter=Q(status="draft")),
        submitted=Count("id", filter=Q(status="submitted")),
        approved=Count("id", filter=Q(status="approved")),
        converted=Count("id", filter=Q(status="converted")),
    )
    order_agg = order_qs.aggregate(
        total=Count("id"),
        draft=Count("id", filter=Q(status="draft")),
        pending_approval=Count("id", filter=Q(status__in=["submitted", "pending_approval"])),
        approved=Count("id", filter=Q(status="approved")),
        partially_received=Count("id", filter=Q(status="partially_received")),
        fully_received=Count("id", filter=Q(status="fully_received")),
    )
    receipt_agg = receipt_qs.aggregate(
        total=Count("id"),
        draft=Count("id", filter=Q(status="draft")),
        partially_posted=Count("id", filter=Q(status="partially_posted")),
        posted=Count("id", filter=Q(status="posted")),
    )
    return {
        "requests": {k: (v or 0) for k, v in req_agg.items()},
        "orders": {k: (v or 0) for k, v in order_agg.items()},
        "receipts": {k: (v or 0) for k, v in receipt_agg.items()},
    }


def get_procurement_health(scope, *, days=30):
    today = timezone.now().date()
    now = timezone.now()
    order_qs = _order_qs(scope)
    request_qs = _request_qs(scope)
    receipt_qs = _receipt_qs(scope)
    approval_qs = _approval_qs(scope)
    return {
        "overdue_orders": order_qs.filter(expected_delivery_date__lt=today, status__in=["approved", "partially_received"]).count(),
        "orders_without_delivery_date": order_qs.filter(expected_delivery_date__isnull=True, status__in=["approved", "partially_received"]).count(),
        "orders_without_receipts": order_qs.filter(receipts__isnull=True, status__in=["approved", "partially_received"]).count(),
        "pending_approvals": approval_qs.filter(status="pending").count(),
        "overdue_approvals": approval_qs.filter(status="pending", due_at__lt=now).count(),
        "unassigned_approvals": approval_qs.filter(assigned_to__isnull=True, status="pending").count(),
        "requests_pending_conversion": request_qs.filter(status="approved", converted_order__isnull=True).count(),
        "draft_receipts": receipt_qs.filter(status="draft").count(),
        "unposted_receipts": receipt_qs.filter(status__in=["draft", "partially_posted"]).count(),
        "requests_without_supplier": request_qs.filter(preferred_supplier__isnull=True, status__in=["draft", "submitted"]).count(),
        "requests_without_warehouse": request_qs.filter(warehouse__isnull=True, status__in=["draft", "submitted"]).count(),
    }


def get_procurement_activity(scope, *, days=30, limit=50):
    from apps.common.models import AuditEvent
    start, end = date_bounds(scope, days=days)
    tenant = tenant_or_none(scope)
    if tenant is None:
        return []
    return list(AuditEvent.objects.filter(tenant=tenant, target_type__startswith="procurement.", created_at__gte=start, created_at__lte=end).order_by("-created_at")[:limit])


def get_procurement_dashboard_data(scope, *, days=30):
    return {
        "overview": get_procurement_overview(scope, days=days),
        "pipeline": get_procurement_pipeline(scope),
        "health": get_procurement_health(scope, days=days),
        "recent_requests": list(get_recent_purchase_requests(scope, days=days)[:5].values("id", "reference", "title", "status", "created_at")),
        "recent_orders": list(get_recent_purchase_orders(scope, days=days)[:5].values("id", "reference", "supplier_id", "status", "priority", "created_at")),
        "recent_receipts": list(get_recent_goods_receipts(scope, days=days)[:5].values("id", "reference", "purchase_order_id", "status", "created_at")),
        "pending_approvals": list(get_pending_approvals(scope)[:5].values("id", "target_type", "target_id", "step_order", "due_at")),
    }


def _trunc(bucket):
    return TruncHour if bucket == "hour" else TruncDay


def get_purchase_requests_trend(scope, *, days=30, bucket="day"):
    start, end = date_bounds(scope, days=days)
    qs = _request_qs(scope).filter(created_at__gte=start, created_at__lte=end)
    return list(qs.annotate(bucket=_trunc(bucket)("created_at")).values("bucket").annotate(count=Count("id")).order_by("bucket"))


def get_purchase_orders_trend(scope, *, days=30, bucket="day"):
    start, end = date_bounds(scope, days=days)
    qs = _order_qs(scope).filter(created_at__gte=start, created_at__lte=end)
    return list(qs.annotate(bucket=_trunc(bucket)("created_at")).values("bucket").annotate(count=Count("id")).order_by("bucket"))


def get_goods_receipts_trend(scope, *, days=30, bucket="day"):
    start, end = date_bounds(scope, days=days)
    qs = _receipt_qs(scope).filter(created_at__gte=start, created_at__lte=end)
    return list(qs.annotate(bucket=_trunc(bucket)("created_at")).values("bucket").annotate(count=Count("id")).order_by("bucket"))


def get_purchase_orders_value_trend(scope, *, days=30, bucket="day"):
    start, end = date_bounds(scope, days=days)
    qs = _order_line_qs(scope).filter(purchase_order__created_at__gte=start, purchase_order__created_at__lte=end)
    return list(qs.annotate(bucket=_trunc(bucket)("purchase_order__created_at")).values("bucket").annotate(total_value=_decimal_sum("line_total")).order_by("bucket"))


def get_supplier_lead_time(scope, *, days=90, limit=10):
    from apps.procurement.constants import PurchaseOrderStatus
    start, end = date_bounds(scope, days=days)
    qs = _order_qs(scope).filter(status=PurchaseOrderStatus.FULLY_RECEIVED, created_at__gte=start, created_at__lte=end)
    rows = _lead_time_rows(qs)
    by_supplier = {}
    for row in rows:
        bucket = by_supplier.setdefault(row["supplier_id"], {"supplier_id": row["supplier_id"], "supplier_name": "", "orders": 0, "total_lead_hours": 0.0})
        bucket["orders"] += 1
        bucket["total_lead_hours"] += row["lead_hours"]
    result = [
        {"supplier_id": b["supplier_id"], "supplier_name": b["supplier_name"], "orders": b["orders"], "avg_lead_hours": round(b["total_lead_hours"] / b["orders"], 2)}
        for b in by_supplier.values()
    ]
    result.sort(key=lambda r: r["avg_lead_hours"])
    return result[:limit]


def get_supplier_fulfillment_rate(scope, *, days=90):
    from apps.procurement.constants import PurchaseOrderStatus
    start, end = date_bounds(scope, days=days)
    qs = _order_qs(scope).filter(created_at__gte=start, created_at__lte=end)
    agg = qs.aggregate(total=Count("id"), fulfilled=Count("id", filter=Q(status__in=[PurchaseOrderStatus.FULLY_RECEIVED, PurchaseOrderStatus.CLOSED])))
    total = agg["total"] or 0
    fulfilled = agg["fulfilled"] or 0
    return {
        "total_orders": total,
        "fulfilled_orders": fulfilled,
        "fulfillment_rate_pct": round((fulfilled / total) * 100, 2) if total else 0.0,
    }


def get_supplier_performance_summary(scope, *, days=90, limit=10):
    start, end = date_bounds(scope, days=days)
    qs = _order_qs(scope).filter(created_at__gte=start, created_at__lte=end).select_related("supplier").prefetch_related("lines")
    by_supplier = {}
    for order in qs:
        bucket = by_supplier.setdefault(str(order.supplier_id), {
            "supplier_id": str(order.supplier_id),
            "supplier_name": order.supplier.name if order.supplier else "",
            "orders": 0,
            "total_value": 0.0,
            "fully_received": 0,
            "rejected": 0,
            "cancelled": 0,
        })
        bucket["orders"] += 1
        bucket["total_value"] += sum(float(line.line_total or 0) for line in order.lines.all())
        if order.status == "fully_received": bucket["fully_received"] += 1
        elif order.status == "rejected": bucket["rejected"] += 1
        elif order.status == "cancelled": bucket["cancelled"] += 1
    rows = []
    for bucket in by_supplier.values():
        rows.append({
            **bucket,
            "total_value": str(bucket["total_value"]),
            "fulfillment_rate_pct": round((bucket["fully_received"] / bucket["orders"]) * 100, 2) if bucket["orders"] else 0.0,
            "rejection_rate_pct": round((bucket["rejected"] / bucket["orders"]) * 100, 2) if bucket["orders"] else 0.0,
        })
    rows.sort(key=lambda r: r["orders"], reverse=True)
    return rows[:limit]


def get_warehouse_throughput(scope, *, days=30, limit=10):
    qs = _posted_receipt_lines(scope, days)
    return list(qs.values("goods_receipt__warehouse_id", "goods_receipt__warehouse__name").annotate(receipts=Count("goods_receipt_id", distinct=True), total_quantity=_decimal_sum("quantity")).order_by("-total_quantity")[:limit])


def get_product_procurement_frequency(scope, *, days=90, limit=20):
    start, end = date_bounds(scope, days=days)
    qs = _order_line_qs(scope).filter(purchase_order__created_at__gte=start, purchase_order__created_at__lte=end)
    return list(qs.values("product_sku", "product_name").annotate(orders=Count("purchase_order_id", distinct=True), lines=Count("id"), total_quantity=_decimal_sum("quantity")).order_by("-orders", "-total_quantity")[:limit])


def get_outstanding_quantity_summary(scope):
    agg = _order_line_qs(scope).filter(received_quantity__lt=F("quantity")).aggregate(lines=Count("id"), total_outstanding=_decimal_sum(F("quantity") - F("received_quantity")))
    return {"lines": agg["lines"] or 0, "total_outstanding": str(agg["total_outstanding"] or 0)}


def get_procurement_cycle_time(scope, *, days=90):
    from apps.procurement.constants import PurchaseOrderStatus
    start, end = date_bounds(scope, days=days)
    qs = _order_qs(scope).filter(status=PurchaseOrderStatus.FULLY_RECEIVED, created_at__gte=start, created_at__lte=end, approved_at__isnull=False)
    rows = []
    for order in qs:
        latest = order.receipts.order_by("-posted_at").first()
        if not latest or not latest.posted_at:
            continue
        rows.append({
            "order_id": str(order.id),
            "reference": order.reference,
            "approval_hours": round((order.approved_at - order.created_at).total_seconds() / 3600, 2),
            "delivery_hours": round((latest.posted_at - order.approved_at).total_seconds() / 3600, 2),
            "total_hours": round((latest.posted_at - order.created_at).total_seconds() / 3600, 2),
        })
    if not rows:
        return {"orders": 0, "avg_approval_hours": 0.0, "avg_delivery_hours": 0.0, "avg_total_hours": 0.0, "rows": []}
    return {
        "orders": len(rows),
        "avg_approval_hours": round(sum(r["approval_hours"] for r in rows) / len(rows), 2),
        "avg_delivery_hours": round(sum(r["delivery_hours"] for r in rows) / len(rows), 2),
        "avg_total_hours": round(sum(r["total_hours"] for r in rows) / len(rows), 2),
        "rows": rows,
    }


def get_approval_cycle_time(scope, *, days=90):
    start, end = date_bounds(scope, days=days)
    qs = _approval_qs(scope).filter(decided_at__gte=start, decided_at__lte=end, decided_at__isnull=False)
    rows = [
        {
            "approval_id": str(a.id),
            "target_type": a.target_type,
            "target_id": a.target_id,
            "status": a.status,
            "decision": a.decision,
            "hours": round((a.decided_at - a.created_at).total_seconds() / 3600, 2),
        }
        for a in qs
    ]
    if not rows:
        return {"approvals": 0, "avg_hours": 0.0, "rows": []}
    return {
        "approvals": len(rows),
        "avg_hours": round(sum(r["hours"] for r in rows) / len(rows), 2),
        "rows": rows,
    }


def get_procurement_bottlenecks(scope, *, days=30):
    now = timezone.now()
    today = now.date()
    cutoff = now - timedelta(days=days)
    order_qs = _order_qs(scope)
    request_qs = _request_qs(scope)
    receipt_qs = _receipt_qs(scope)
    approval_qs = _approval_qs(scope)
    return {
        "overdue_orders": order_qs.filter(expected_delivery_date__lt=today, status__in=["approved", "partially_received"]).count(),
        "orders_stuck_approved": order_qs.filter(status="approved", approved_at__lt=cutoff).count(),
        "orders_stuck_pending_approval": order_qs.filter(status__in=["submitted", "pending_approval"], submitted_at__lt=cutoff).count(),
        "requests_stuck_approved": request_qs.filter(status="approved", decided_at__lt=cutoff, converted_order__isnull=True).count(),
        "receipts_stuck_draft": receipt_qs.filter(status="draft", created_at__lt=cutoff).count(),
        "approvals_stuck_pending": approval_qs.filter(status="pending", created_at__lt=cutoff).count(),
        "approvals_overdue": approval_qs.filter(status="pending", due_at__lt=now).count(),
    }