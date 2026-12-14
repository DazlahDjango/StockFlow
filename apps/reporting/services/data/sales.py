# apps/reporting/services/data/sales.py
from datetime import timedelta
from decimal import Decimal

from django.db.models import Count, F, Q, Sum
from django.db.models.functions import TruncDate, TruncMonth
from django.utils import timezone

from apps.reporting.services.data._common import date_bounds, decimal_str, tenant_or_none

__all__ = [
    "get_orders", "get_orders_by_status", "get_orders_by_priority", "get_orders_by_source",
    "get_orders_by_customer", "get_orders_by_product", "get_orders_by_warehouse",
    "get_orders_summary", "get_orders_by_day", "get_orders_by_month", "get_open_orders",
    "get_overdue_orders", "get_pending_approval_orders", "get_on_hold_orders", "get_expiring_orders",
    "get_approvals", "get_approvals_pending", "get_approvals_summary",
    "get_cancellations", "get_cancellations_by_reason", "get_cancellations_summary",
    "get_availability_snapshots", "get_availability_summary",
    "get_reservations", "get_reservations_active", "get_reservations_expiring",
    "get_reservations_by_product", "get_reservations_summary",
    "get_fulfilments", "get_fulfilments_by_status", "get_fulfilments_summary",
    "get_dispatches", "get_dispatches_by_status", "get_dispatches_by_carrier", "get_dispatches_summary",
    "get_returns", "get_returns_by_status", "get_returns_by_reason", "get_returns_by_disposition",
    "get_returns_summary",
    "get_customers", "get_customers_by_status", "get_customers_by_tier", "get_customers_by_type",
    "get_customers_credit_usage", "get_customers_top_value", "get_customers_aging", "get_customers_new",
    "get_customers_summary",
    "get_notes", "get_notes_by_type", "get_notes_summary",
    "get_policies", "get_policies_summary",
    "get_sales_audit_events", "get_sales_audit_for_order", "get_sales_audit_for_customer",
    "get_sales_audit_summary", "get_sales_activity_feed",
]


def _warehouse_ids(scope):
    raw = getattr(scope, "warehouse_ids", None)
    if raw is None:
        return None
    return list(raw)


def _filter_warehouse(qs, scope, field="warehouse_id"):
    ids = _warehouse_ids(scope)
    if ids is None:
        return qs
    if not ids:
        return qs.none()
    return qs.filter(**{f"{field}__in": ids})


def _order_qs(scope):
    from apps.sales.models import SalesOrder
    tenant = tenant_or_none(scope)
    if tenant is None:
        return SalesOrder.objects.none()
    return _filter_warehouse(SalesOrder.objects.for_tenant(tenant).active(), scope)


def _line_qs(scope):
    from apps.sales.models import SalesOrderLine
    tenant = tenant_or_none(scope)
    if tenant is None:
        return SalesOrderLine.objects.none()
    return _filter_warehouse(SalesOrderLine.objects.for_tenant(tenant).active(), scope, field="order__warehouse_id")


def _cancellation_qs(scope):
    from apps.sales.models import Cancellation
    tenant = tenant_or_none(scope)
    if tenant is None:
        return Cancellation.objects.none()
    return _filter_warehouse(Cancellation.objects.for_tenant(tenant).active(), scope, field="order__warehouse_id")


def _reservation_qs(scope):
    from apps.sales.models import Reservation
    tenant = tenant_or_none(scope)
    if tenant is None:
        return Reservation.objects.none()
    return _filter_warehouse(Reservation.objects.for_tenant(tenant).active(), scope)


def _fulfilment_qs(scope):
    from apps.sales.models import Fulfilment
    tenant = tenant_or_none(scope)
    if tenant is None:
        return Fulfilment.objects.none()
    return _filter_warehouse(Fulfilment.objects.for_tenant(tenant).active(), scope)


def _dispatch_qs(scope):
    from apps.sales.models import Dispatch
    tenant = tenant_or_none(scope)
    if tenant is None:
        return Dispatch.objects.none()
    return _filter_warehouse(Dispatch.objects.for_tenant(tenant).active(), scope)


def _return_qs(scope):
    from apps.sales.models import ReturnOrder
    tenant = tenant_or_none(scope)
    if tenant is None:
        return ReturnOrder.objects.none()
    return _filter_warehouse(ReturnOrder.objects.for_tenant(tenant).active(), scope)


def _return_line_qs(scope):
    from apps.sales.models import ReturnOrderLine
    tenant = tenant_or_none(scope)
    if tenant is None:
        return ReturnOrderLine.objects.none()
    return _filter_warehouse(ReturnOrderLine.objects.for_tenant(tenant).active(), scope, field="return_order__warehouse_id")


def _customer_qs(scope):
    from apps.sales.models import Customer
    tenant = tenant_or_none(scope)
    if tenant is None:
        return Customer.objects.none()
    return Customer.objects.for_tenant(tenant).active()


def _note_qs(scope):
    from apps.sales.models import SalesNote
    tenant = tenant_or_none(scope)
    if tenant is None:
        return SalesNote.objects.none()
    return SalesNote.objects.for_tenant(tenant).active()


def _policy_qs(scope):
    from apps.sales.models import SalesPolicy
    tenant = tenant_or_none(scope)
    if tenant is None:
        return SalesPolicy.objects.none()
    return SalesPolicy.objects.for_tenant(tenant)


def _audit_qs(scope):
    from apps.common.models import AuditEvent
    tenant = tenant_or_none(scope)
    if tenant is None:
        return AuditEvent.objects.none()
    return AuditEvent.objects.filter(tenant=tenant, target_type__startswith="sales.")


def get_orders(scope, *, status=None, priority=None, source=None, customer_id=None, days=None):
    qs = _order_qs(scope)
    if status: qs = qs.filter(status__in=status if isinstance(status, (list, tuple, set)) else [status])
    if priority: qs = qs.filter(priority__in=priority if isinstance(priority, (list, tuple, set)) else [priority])
    if source: qs = qs.filter(source=source)
    if customer_id: qs = qs.filter(customer_id=customer_id)
    if days is not None:
        start, end = date_bounds(scope, days=days)
        qs = qs.filter(created_at__gte=start, created_at__lte=end)
    return qs.order_by("-created_at", "-id")


def get_orders_by_status(scope, *, days=None):
    qs = _order_qs(scope)
    if days is not None:
        start, end = date_bounds(scope, days=days)
        qs = qs.filter(created_at__gte=start, created_at__lte=end)
    return list(qs.values("status").annotate(count=Count("id")).order_by("status"))


def get_orders_by_priority(scope, *, days=None):
    qs = _order_qs(scope)
    if days is not None:
        start, end = date_bounds(scope, days=days)
        qs = qs.filter(created_at__gte=start, created_at__lte=end)
    return list(qs.values("priority").annotate(count=Count("id")).order_by("priority"))


def get_orders_by_source(scope, *, days=None):
    qs = _order_qs(scope)
    if days is not None:
        start, end = date_bounds(scope, days=days)
        qs = qs.filter(created_at__gte=start, created_at__lte=end)
    return list(qs.values("source").annotate(count=Count("id")).order_by("source"))


def get_orders_by_customer(scope, *, days=None, limit=50):
    qs = _order_qs(scope)
    if days is not None:
        start, end = date_bounds(scope, days=days)
        qs = qs.filter(created_at__gte=start, created_at__lte=end)
    rows = list(qs.values("customer_id", "customer_name").annotate(order_count=Count("id"), total_amount=Sum("total_amount")).order_by("-total_amount")[:limit])
    return [
        {"customer_id": str(r["customer_id"]) if r["customer_id"] else None, "customer_name": r["customer_name"] or "", "order_count": r["order_count"], "total_amount": decimal_str(r["total_amount"])}
        for r in rows
    ]


def get_orders_by_product(scope, *, days=None, limit=50):
    qs = _line_qs(scope)
    if days is not None:
        start, end = date_bounds(scope, days=days)
        qs = qs.filter(order__created_at__gte=start, order__created_at__lte=end)
    rows = list(qs.values("sku", "product_name").annotate(line_count=Count("id"), total_quantity=Sum("quantity_ordered"), total_amount=Sum("total_amount")).order_by("-total_amount")[:limit])
    return [
        {"sku": r["sku"], "product_name": r["product_name"] or "", "line_count": r["line_count"], "total_quantity": decimal_str(r["total_quantity"]), "total_amount": decimal_str(r["total_amount"])}
        for r in rows
    ]


def get_orders_by_warehouse(scope, *, days=None):
    qs = _order_qs(scope)
    if days is not None:
        start, end = date_bounds(scope, days=days)
        qs = qs.filter(created_at__gte=start, created_at__lte=end)
    rows = list(qs.values("warehouse_id").annotate(order_count=Count("id"), total_amount=Sum("total_amount")).order_by("-total_amount"))
    return [{"warehouse_id": str(r["warehouse_id"]) if r["warehouse_id"] else None, "order_count": r["order_count"], "total_amount": decimal_str(r["total_amount"])} for r in rows]


def get_orders_summary(scope, *, days=30):
    start, end = date_bounds(scope, days=days)
    qs = _order_qs(scope).filter(created_at__gte=start, created_at__lte=end)
    agg = qs.aggregate(
        order_count=Count("id"),
        total_amount=Sum("total_amount"),
        total_discount=Sum("discount_amount"),
        total_tax=Sum("tax_amount"),
        total_quantity=Sum("total_ordered_quantity"),
        total_fulfilled_quantity=Sum("total_fulfilled_quantity"),
        total_dispatched_quantity=Sum("total_dispatched_quantity"),
        total_returned_quantity=Sum("total_returned_quantity"),
        draft_count=Count("id", filter=Q(status="draft")),
        pending_approval_count=Count("id", filter=Q(status="pending_approval")),
        confirmed_count=Count("id", filter=Q(status="confirmed")),
        reserved_count=Count("id", filter=Q(status="reserved")),
        fulfilled_count=Count("id", filter=Q(status="fulfilled")),
        dispatched_count=Count("id", filter=Q(status="dispatched")),
        completed_count=Count("id", filter=Q(status="completed")),
        cancelled_count=Count("id", filter=Q(status="cancelled")),
        returned_count=Count("id", filter=Q(status="returned")),
        on_hold_count=Count("id", filter=Q(status="on_hold")),
        expired_count=Count("id", filter=Q(status="expired")),
    )
    return {
        "order_count": agg["order_count"] or 0,
        "total_amount": decimal_str(agg["total_amount"]),
        "total_discount": decimal_str(agg["total_discount"]),
        "total_tax": decimal_str(agg["total_tax"]),
        "total_quantity": decimal_str(agg["total_quantity"]),
        "total_fulfilled_quantity": decimal_str(agg["total_fulfilled_quantity"]),
        "total_dispatched_quantity": decimal_str(agg["total_dispatched_quantity"]),
        "total_returned_quantity": decimal_str(agg["total_returned_quantity"]),
        "by_status": {
            "draft": agg["draft_count"] or 0,
            "pending_approval": agg["pending_approval_count"] or 0,
            "confirmed": agg["confirmed_count"] or 0,
            "reserved": agg["reserved_count"] or 0,
            "fulfilled": agg["fulfilled_count"] or 0,
            "dispatched": agg["dispatched_count"] or 0,
            "completed": agg["completed_count"] or 0,
            "cancelled": agg["cancelled_count"] or 0,
            "returned": agg["returned_count"] or 0,
            "on_hold": agg["on_hold_count"] or 0,
            "expired": agg["expired_count"] or 0,
        },
        "start_date": start.isoformat() if start else None,
        "end_date": end.isoformat() if end else None,
    }


def get_orders_by_day(scope, *, days=30):
    start, end = date_bounds(scope, days=days)
    qs = _order_qs(scope).filter(created_at__gte=start, created_at__lte=end)
    rows = qs.annotate(day=TruncDate("created_at")).values("day").annotate(order_count=Count("id"), total_amount=Sum("total_amount")).order_by("day")
    return [{"day": r["day"].isoformat() if r["day"] else None, "order_count": r["order_count"], "total_amount": decimal_str(r["total_amount"])} for r in rows]


def get_orders_by_month(scope, *, days=365):
    start, end = date_bounds(scope, days=days)
    qs = _order_qs(scope).filter(created_at__gte=start, created_at__lte=end)
    rows = qs.annotate(month=TruncMonth("created_at")).values("month").annotate(order_count=Count("id"), total_amount=Sum("total_amount")).order_by("month")
    return [{"month": r["month"].isoformat() if r["month"] else None, "order_count": r["order_count"], "total_amount": decimal_str(r["total_amount"])} for r in rows]


def get_open_orders(scope):
    return _order_qs(scope).open().order_by("-created_at", "-id")


def get_overdue_orders(scope):
    return _order_qs(scope).overdue().order_by("expected_dispatch_at", "id")


def get_pending_approval_orders(scope):
    return _order_qs(scope).pending_approval().order_by("created_at", "id")


def get_on_hold_orders(scope):
    return _order_qs(scope).on_hold().order_by("-created_at", "-id")


def get_expiring_orders(scope, *, days=7):
    now = timezone.now()
    cutoff = now + timedelta(days=days)
    return _order_qs(scope).filter(expires_at__isnull=False, expires_at__gte=now, expires_at__lte=cutoff).exclude(status__in=["completed", "cancelled", "returned", "expired"]).order_by("expires_at")


def get_approvals(scope, *, approval_status=None, days=None):
    qs = _order_qs(scope)
    if approval_status: qs = qs.filter(approval_status=approval_status)
    if days is not None:
        start, end = date_bounds(scope, days=days)
        qs = qs.filter(created_at__gte=start, created_at__lte=end)
    return qs.order_by("-created_at", "-id")


def get_approvals_pending(scope):
    return _order_qs(scope).pending_approval().order_by("created_at", "id")


def get_approvals_summary(scope, *, days=30):
    start, end = date_bounds(scope, days=days)
    qs = _order_qs(scope).filter(created_at__gte=start, created_at__lte=end)
    agg = qs.aggregate(
        total=Count("id"),
        not_required=Count("id", filter=Q(approval_status="not_required")),
        pending=Count("id", filter=Q(approval_status="pending")),
        approved=Count("id", filter=Q(approval_status="approved")),
        rejected=Count("id", filter=Q(approval_status="rejected")),
        escalated=Count("id", filter=Q(approval_status="escalated")),
    )
    return {k: (v or 0) for k, v in agg.items()}


def get_cancellations(scope, *, status=None, reason=None, days=None):
    qs = _cancellation_qs(scope)
    if status: qs = qs.filter(status__in=status if isinstance(status, (list, tuple, set)) else [status])
    if reason: qs = qs.filter(reason=reason)
    if days is not None:
        start, end = date_bounds(scope, days=days)
        qs = qs.filter(created_at__gte=start, created_at__lte=end)
    return qs.order_by("-created_at", "-id")


def get_cancellations_by_reason(scope, *, days=None):
    qs = _cancellation_qs(scope)
    if days is not None:
        start, end = date_bounds(scope, days=days)
        qs = qs.filter(created_at__gte=start, created_at__lte=end)
    return list(qs.values("reason").annotate(count=Count("id")).order_by("-count"))


def get_cancellations_summary(scope, *, days=30):
    start, end = date_bounds(scope, days=days)
    qs = _cancellation_qs(scope).filter(created_at__gte=start, created_at__lte=end)
    agg = qs.aggregate(
        total=Count("id"),
        requested=Count("id", filter=Q(status="requested")),
        approved=Count("id", filter=Q(status="approved")),
        rejected=Count("id", filter=Q(status="rejected")),
        completed=Count("id", filter=Q(status="completed")),
    )
    return {k: (v or 0) for k, v in agg.items()}


def get_availability_snapshots(scope, *, warehouse_id=None):
    from apps.inventory.models import StockBalance
    tenant = tenant_or_none(scope)
    if tenant is None:
        return StockBalance.objects.none()
    qs = _filter_warehouse(StockBalance.objects.for_tenant(tenant).active(), scope)
    if warehouse_id: qs = qs.filter(warehouse_id=warehouse_id)
    return qs.order_by("warehouse_id", "product_id")


def get_availability_summary(scope, *, warehouse_id=None):
    from apps.inventory.models import StockBalance
    tenant = tenant_or_none(scope)
    if tenant is None:
        return {"total_balances": 0, "total_on_hand": "0", "total_reserved": "0", "available": "0", "out_of_stock_count": 0}
    qs = _filter_warehouse(StockBalance.objects.for_tenant(tenant).active(), scope)
    if warehouse_id: qs = qs.filter(warehouse_id=warehouse_id)
    agg = qs.aggregate(
        total_balances=Count("id"),
        total_on_hand=Sum("quantity_on_hand"),
        total_reserved=Sum("quantity_reserved"),
        out_of_stock_count=Count("id", filter=Q(quantity_on_hand__lte=0)),
    )
    on_hand = agg["total_on_hand"] or Decimal("0")
    reserved = agg["total_reserved"] or Decimal("0")
    return {
        "total_balances": agg["total_balances"] or 0,
        "total_on_hand": decimal_str(on_hand),
        "total_reserved": decimal_str(reserved),
        "available": decimal_str(on_hand - reserved if on_hand > reserved else Decimal("0")),
        "out_of_stock_count": agg["out_of_stock_count"] or 0,
    }


def get_reservations(scope, *, status=None, days=None):
    qs = _reservation_qs(scope)
    if status: qs = qs.filter(status__in=status if isinstance(status, (list, tuple, set)) else [status])
    if days is not None:
        start, end = date_bounds(scope, days=days)
        qs = qs.filter(created_at__gte=start, created_at__lte=end)
    return qs.order_by("-created_at", "-id")


def get_reservations_active(scope):
    return _reservation_qs(scope).active().order_by("expires_at", "id")


def get_reservations_expiring(scope, *, days=1):
    moment = timezone.now() + timedelta(days=days)
    return _reservation_qs(scope).active().filter(expires_at__isnull=False, expires_at__lte=moment).order_by("expires_at")


def get_reservations_by_product(scope, *, days=None, limit=50):
    qs = _reservation_qs(scope).active()
    if days is not None:
        start, end = date_bounds(scope, days=days)
        qs = qs.filter(created_at__gte=start, created_at__lte=end)
    rows = list(qs.values("product_id").annotate(reservation_count=Count("id"), total_reserved=Sum("quantity_reserved")).order_by("-total_reserved")[:limit])
    return [{"product_id": str(r["product_id"]) if r["product_id"] else None, "reservation_count": r["reservation_count"], "total_reserved": decimal_str(r["total_reserved"])} for r in rows]


def get_reservations_summary(scope, *, days=30):
    start, end = date_bounds(scope, days=days)
    qs = _reservation_qs(scope).filter(created_at__gte=start, created_at__lte=end)
    agg = qs.aggregate(
        total=Count("id"),
        active=Count("id", filter=Q(status="active")),
        partially_consumed=Count("id", filter=Q(status="partially_consumed")),
        consumed=Count("id", filter=Q(status="consumed")),
        released=Count("id", filter=Q(status="released")),
        expired=Count("id", filter=Q(status="expired")),
        cancelled=Count("id", filter=Q(status="cancelled")),
        total_reserved=Sum("quantity_reserved"),
        total_consumed=Sum("quantity_consumed"),
        total_released=Sum("quantity_released"),
    )
    return {
        "total": agg["total"] or 0,
        "active": agg["active"] or 0,
        "partially_consumed": agg["partially_consumed"] or 0,
        "consumed": agg["consumed"] or 0,
        "released": agg["released"] or 0,
        "expired": agg["expired"] or 0,
        "cancelled": agg["cancelled"] or 0,
        "total_reserved": decimal_str(agg["total_reserved"]),
        "total_consumed": decimal_str(agg["total_consumed"]),
        "total_released": decimal_str(agg["total_released"]),
    }


def get_fulfilments(scope, *, status=None, days=None):
    qs = _fulfilment_qs(scope)
    if status: qs = qs.filter(status__in=status if isinstance(status, (list, tuple, set)) else [status])
    if days is not None:
        start, end = date_bounds(scope, days=days)
        qs = qs.filter(created_at__gte=start, created_at__lte=end)
    return qs.order_by("-created_at", "-id")


def get_fulfilments_by_status(scope, *, days=None):
    qs = _fulfilment_qs(scope)
    if days is not None:
        start, end = date_bounds(scope, days=days)
        qs = qs.filter(created_at__gte=start, created_at__lte=end)
    return list(qs.values("status").annotate(count=Count("id")).order_by("status"))


def get_fulfilments_summary(scope, *, days=30):
    start, end = date_bounds(scope, days=days)
    qs = _fulfilment_qs(scope).filter(created_at__gte=start, created_at__lte=end)
    agg = qs.aggregate(
        total=Count("id"),
        pending=Count("id", filter=Q(status="pending")),
        picking=Count("id", filter=Q(status="picking")),
        picked=Count("id", filter=Q(status="picked")),
        packing=Count("id", filter=Q(status="packing")),
        packed=Count("id", filter=Q(status="packed")),
        ready_for_dispatch=Count("id", filter=Q(status="ready_for_dispatch")),
        dispatched=Count("id", filter=Q(status="dispatched")),
        cancelled=Count("id", filter=Q(status="cancelled")),
        failed=Count("id", filter=Q(status="failed")),
        total_required=Sum("quantity_required"),
        total_fulfilled=Sum("quantity_fulfilled"),
    )
    return {
        "total": agg["total"] or 0,
        "by_status": {
            "pending": agg["pending"] or 0,
            "picking": agg["picking"] or 0,
            "picked": agg["picked"] or 0,
            "packing": agg["packing"] or 0,
            "packed": agg["packed"] or 0,
            "ready_for_dispatch": agg["ready_for_dispatch"] or 0,
            "dispatched": agg["dispatched"] or 0,
            "cancelled": agg["cancelled"] or 0,
            "failed": agg["failed"] or 0,
        },
        "total_required": decimal_str(agg["total_required"]),
        "total_fulfilled": decimal_str(agg["total_fulfilled"]),
    }


def get_dispatches(scope, *, status=None, carrier=None, days=None):
    qs = _dispatch_qs(scope)
    if status: qs = qs.filter(status__in=status if isinstance(status, (list, tuple, set)) else [status])
    if carrier: qs = qs.filter(carrier=carrier)
    if days is not None:
        start, end = date_bounds(scope, days=days)
        qs = qs.filter(created_at__gte=start, created_at__lte=end)
    return qs.order_by("-created_at", "-id")


def get_dispatches_by_status(scope, *, days=None):
    qs = _dispatch_qs(scope)
    if days is not None:
        start, end = date_bounds(scope, days=days)
        qs = qs.filter(created_at__gte=start, created_at__lte=end)
    return list(qs.values("status").annotate(count=Count("id")).order_by("status"))


def get_dispatches_by_carrier(scope, *, days=None, limit=20):
    qs = _dispatch_qs(scope).exclude(carrier="")
    if days is not None:
        start, end = date_bounds(scope, days=days)
        qs = qs.filter(created_at__gte=start, created_at__lte=end)
    return list(qs.values("carrier").annotate(dispatch_count=Count("id"), total_quantity=Sum("quantity_dispatched")).order_by("-dispatch_count")[:limit])


def get_dispatches_summary(scope, *, days=30):
    start, end = date_bounds(scope, days=days)
    qs = _dispatch_qs(scope).filter(created_at__gte=start, created_at__lte=end)
    agg = qs.aggregate(
        total=Count("id"),
        draft=Count("id", filter=Q(status="draft")),
        ready=Count("id", filter=Q(status="ready")),
        in_transit=Count("id", filter=Q(status="in_transit")),
        delivered=Count("id", filter=Q(status="delivered")),
        failed=Count("id", filter=Q(status="failed")),
        returned=Count("id", filter=Q(status="returned")),
        cancelled=Count("id", filter=Q(status="cancelled")),
        total_quantity=Sum("quantity_dispatched"),
    )
    return {
        "total": agg["total"] or 0,
        "by_status": {
            "draft": agg["draft"] or 0,
            "ready": agg["ready"] or 0,
            "in_transit": agg["in_transit"] or 0,
            "delivered": agg["delivered"] or 0,
            "failed": agg["failed"] or 0,
            "returned": agg["returned"] or 0,
            "cancelled": agg["cancelled"] or 0,
        },
        "total_quantity": decimal_str(agg["total_quantity"]),
    }


def get_returns(scope, *, status=None, reason=None, days=None):
    qs = _return_qs(scope)
    if status: qs = qs.filter(status__in=status if isinstance(status, (list, tuple, set)) else [status])
    if reason: qs = qs.filter(reason__in=reason if isinstance(reason, (list, tuple, set)) else [reason])
    if days is not None:
        start, end = date_bounds(scope, days=days)
        qs = qs.filter(created_at__gte=start, created_at__lte=end)
    return qs.order_by("-created_at", "-id")


def get_returns_by_status(scope, *, days=None):
    qs = _return_qs(scope)
    if days is not None:
        start, end = date_bounds(scope, days=days)
        qs = qs.filter(created_at__gte=start, created_at__lte=end)
    return list(qs.values("status").annotate(count=Count("id")).order_by("status"))


def get_returns_by_reason(scope, *, days=None):
    qs = _return_qs(scope)
    if days is not None:
        start, end = date_bounds(scope, days=days)
        qs = qs.filter(created_at__gte=start, created_at__lte=end)
    return list(qs.values("reason").annotate(count=Count("id")).order_by("-count"))


def get_returns_by_disposition(scope, *, days=None):
    qs = _return_line_qs(scope)
    if days is not None:
        start, end = date_bounds(scope, days=days)
        qs = qs.filter(return_order__created_at__gte=start, return_order__created_at__lte=end)
    return list(qs.values("disposition").annotate(line_count=Count("id"), total_quantity=Sum("quantity_returned")).order_by("-total_quantity"))


def get_returns_summary(scope, *, days=30):
    start, end = date_bounds(scope, days=days)
    qs = _return_qs(scope).filter(created_at__gte=start, created_at__lte=end)
    agg = qs.aggregate(
        total=Count("id"),
        requested=Count("id", filter=Q(status="requested")),
        pending_approval=Count("id", filter=Q(status="pending_approval")),
        approved=Count("id", filter=Q(status="approved")),
        rejected=Count("id", filter=Q(status="rejected")),
        received=Count("id", filter=Q(status="received")),
        inspecting=Count("id", filter=Q(status="inspecting")),
        restocked=Count("id", filter=Q(status="restocked")),
        written_off=Count("id", filter=Q(status="written_off")),
        completed=Count("id", filter=Q(status="completed")),
        cancelled=Count("id", filter=Q(status="cancelled")),
        total_quantity=Sum("quantity_returned"),
        total_refund=Sum("refund_amount"),
        total_restocked_quantity=Sum("quantity_restocked"),
        total_written_off_quantity=Sum("quantity_written_off"),
    )
    return {
        "total": agg["total"] or 0,
        "by_status": {
            "requested": agg["requested"] or 0,
            "pending_approval": agg["pending_approval"] or 0,
            "approved": agg["approved"] or 0,
            "rejected": agg["rejected"] or 0,
            "received": agg["received"] or 0,
            "inspecting": agg["inspecting"] or 0,
            "restocked": agg["restocked"] or 0,
            "written_off": agg["written_off"] or 0,
            "completed": agg["completed"] or 0,
            "cancelled": agg["cancelled"] or 0,
        },
        "total_quantity": decimal_str(agg["total_quantity"]),
        "total_refund": decimal_str(agg["total_refund"]),
        "total_restocked_quantity": decimal_str(agg["total_restocked_quantity"]),
        "total_written_off_quantity": decimal_str(agg["total_written_off_quantity"]),
    }


def get_customers(scope, *, status=None, tier=None, customer_type=None, days=None):
    qs = _customer_qs(scope)
    if status: qs = qs.filter(status__in=status if isinstance(status, (list, tuple, set)) else [status])
    if tier: qs = qs.filter(tier__in=tier if isinstance(tier, (list, tuple, set)) else [tier])
    if customer_type: qs = qs.filter(customer_type=customer_type)
    if days is not None:
        start, end = date_bounds(scope, days=days)
        qs = qs.filter(created_at__gte=start, created_at__lte=end)
    return qs.order_by("name", "id")


def get_customers_by_status(scope):
    return list(_customer_qs(scope).values("status").annotate(count=Count("id")).order_by("status"))


def get_customers_by_tier(scope):
    return list(_customer_qs(scope).values("tier").annotate(count=Count("id")).order_by("tier"))


def get_customers_by_type(scope):
    return list(_customer_qs(scope).values("customer_type").annotate(count=Count("id")).order_by("customer_type"))


def get_customers_credit_usage(scope, *, limit=50):
    qs = _customer_qs(scope).filter(credit_limit__gt=0)
    rows = list(qs.annotate(utilization_pct=(F("credit_used") * Decimal("100.0")) / F("credit_limit")).values("id", "customer_number", "name", "credit_limit", "credit_used", "utilization_pct").order_by("-utilization_pct")[:limit])
    return [
        {"customer_id": str(r["id"]), "customer_number": r["customer_number"], "name": r["name"], "credit_limit": decimal_str(r["credit_limit"]), "credit_used": decimal_str(r["credit_used"]), "utilization_pct": decimal_str(r["utilization_pct"])}
        for r in rows
    ]


def get_customers_top_value(scope, *, limit=20, days=None):
    qs = _order_qs(scope)
    if days is not None:
        start, end = date_bounds(scope, days=days)
        qs = qs.filter(created_at__gte=start, created_at__lte=end)
    rows = list(qs.values("customer_id", "customer_name").annotate(order_count=Count("id"), total_amount=Sum("total_amount")).order_by("-total_amount")[:limit])
    return [{"customer_id": str(r["customer_id"]) if r["customer_id"] else None, "customer_name": r["customer_name"] or "", "order_count": r["order_count"], "total_amount": decimal_str(r["total_amount"])} for r in rows]


def get_customers_aging(scope, *, as_of=None):
    from django.db.models import Case, DecimalField, Value, When
    from django.db.models.functions import Coalesce
    as_of = as_of or timezone.now()
    field = DecimalField(max_digits=18, decimal_places=4)
    qs = _order_qs(scope).filter(balance_due__gt=0).exclude(status__in=["cancelled", "returned"])
    agg = qs.aggregate(
        d0_30=Coalesce(Sum(Case(When(created_at__gte=as_of - timedelta(days=30), then="balance_due"), output_field=field)), Value(Decimal("0"))),
        d31_60=Coalesce(Sum(Case(When(created_at__lt=as_of - timedelta(days=30), created_at__gte=as_of - timedelta(days=60), then="balance_due"), output_field=field)), Value(Decimal("0"))),
        d61_90=Coalesce(Sum(Case(When(created_at__lt=as_of - timedelta(days=60), created_at__gte=as_of - timedelta(days=90), then="balance_due"), output_field=field)), Value(Decimal("0"))),
        d91_120=Coalesce(Sum(Case(When(created_at__lt=as_of - timedelta(days=90), created_at__gte=as_of - timedelta(days=120), then="balance_due"), output_field=field)), Value(Decimal("0"))),
        d120_plus=Coalesce(Sum(Case(When(created_at__lt=as_of - timedelta(days=120), then="balance_due"), output_field=field)), Value(Decimal("0"))),
    )
    return {k: decimal_str(v) for k, v in agg.items()}


def get_customers_new(scope, *, days=30):
    start, end = date_bounds(scope, days=days)
    return _customer_qs(scope).filter(created_at__gte=start, created_at__lte=end).order_by("-created_at")


def get_customers_summary(scope, *, days=30):
    start, end = date_bounds(scope, days=days)
    qs = _customer_qs(scope)
    agg = qs.aggregate(
        total=Count("id"),
        active=Count("id", filter=Q(status="active")),
        inactive=Count("id", filter=Q(status="inactive")),
        suspended=Count("id", filter=Q(status="suspended")),
        blacklisted=Count("id", filter=Q(status="blacklisted")),
        prospect=Count("id", filter=Q(status="prospect")),
        new_in_period=Count("id", filter=Q(created_at__gte=start, created_at__lte=end)),
        total_credit_limit=Sum("credit_limit"),
        total_credit_used=Sum("credit_used"),
    )
    return {
        "total": agg["total"] or 0,
        "by_status": {
            "active": agg["active"] or 0,
            "inactive": agg["inactive"] or 0,
            "suspended": agg["suspended"] or 0,
            "blacklisted": agg["blacklisted"] or 0,
            "prospect": agg["prospect"] or 0,
        },
        "new_in_period": agg["new_in_period"] or 0,
        "total_credit_limit": decimal_str(agg["total_credit_limit"]),
        "total_credit_used": decimal_str(agg["total_credit_used"]),
    }


def get_notes(scope, *, note_type=None, visibility=None, days=None):
    qs = _note_qs(scope)
    if note_type: qs = qs.filter(note_type__in=note_type if isinstance(note_type, (list, tuple, set)) else [note_type])
    if visibility: qs = qs.filter(visibility__in=visibility if isinstance(visibility, (list, tuple, set)) else [visibility])
    if days is not None:
        start, end = date_bounds(scope, days=days)
        qs = qs.filter(created_at__gte=start, created_at__lte=end)
    return qs.order_by("-created_at", "-id")


def get_notes_by_type(scope, *, days=None):
    qs = _note_qs(scope)
    if days is not None:
        start, end = date_bounds(scope, days=days)
        qs = qs.filter(created_at__gte=start, created_at__lte=end)
    return list(qs.values("note_type").annotate(count=Count("id")).order_by("-count"))


def get_notes_summary(scope, *, days=30):
    start, end = date_bounds(scope, days=days)
    qs = _note_qs(scope).filter(created_at__gte=start, created_at__lte=end)
    agg = qs.aggregate(
        total=Count("id"),
        pinned=Count("id", filter=Q(pinned=True)),
        internal=Count("id", filter=Q(note_type="internal")),
        customer_facing=Count("id", filter=Q(note_type="customer_facing")),
        follow_up=Count("id", filter=Q(note_type="follow_up")),
        system=Count("id", filter=Q(note_type="system")),
    )
    return {k: (v or 0) for k, v in agg.items()}


def get_policies(scope, *, is_enabled=None, group=None):
    qs = _policy_qs(scope)
    if is_enabled is not None: qs = qs.filter(is_enabled=is_enabled)
    if group: qs = qs.filter(group=group)
    return qs.order_by("group", "key")


def get_policies_summary(scope):
    qs = _policy_qs(scope)
    agg = qs.aggregate(
        total=Count("id"),
        enabled=Count("id", filter=Q(is_enabled=True)),
        disabled=Count("id", filter=Q(is_enabled=False)),
        required=Count("id", filter=Q(is_required=True)),
        overridable=Count("id", filter=Q(is_overridable=True)),
        locked=Count("id", filter=Q(is_overridable=False)),
    )
    return {k: (v or 0) for k, v in agg.items()}


def get_sales_audit_events(scope, *, action=None, actor_id=None, target_type=None, since=None):
    qs = _audit_qs(scope)
    if action: qs = qs.filter(action=action)
    if actor_id: qs = qs.filter(actor_id=actor_id)
    if target_type: qs = qs.filter(target_type=target_type)
    if since: qs = qs.filter(created_at__gte=since)
    return qs.order_by("-created_at", "-id")


def get_sales_audit_for_order(scope, *, order_id):
    return _audit_qs(scope).filter(target_type__in=["sales.sales_order", "sales.order"], target_id=str(order_id)).order_by("-created_at", "-id")


def get_sales_audit_for_customer(scope, *, customer_id):
    from apps.sales.models import SalesOrder
    tenant = tenant_or_none(scope)
    order_ids = []
    if tenant is not None:
        order_ids = [str(i) for i in SalesOrder.objects.for_tenant(tenant).filter(customer_id=customer_id).values_list("id", flat=True)]
    return _audit_qs(scope).filter(
        Q(target_type__in=["sales.customer", "sales.customer_contact"], target_id=str(customer_id))
        | Q(target_type__in=["sales.sales_order", "sales.order"], target_id__in=order_ids)
    ).order_by("-created_at", "-id")


def get_sales_audit_summary(scope, *, days=30):
    start, end = date_bounds(scope, days=days)
    qs = _audit_qs(scope).filter(created_at__gte=start, created_at__lte=end)
    return {
        "total": qs.count(),
        "top_actions": list(qs.values("action").annotate(count=Count("id")).order_by("-count")[:20]),
        "top_target_types": list(qs.values("target_type").annotate(count=Count("id")).order_by("-count")[:20]),
        "top_actors": list(qs.filter(actor__isnull=False).values("actor_id", "actor__email").annotate(count=Count("id")).order_by("-count")[:10]),
    }


def get_sales_activity_feed(scope, *, days=30, limit=50):
    start, end = date_bounds(scope, days=days)
    return list(_audit_qs(scope).filter(created_at__gte=start, created_at__lte=end).order_by("-created_at", "-id")[:limit])