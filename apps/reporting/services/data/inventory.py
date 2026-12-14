# apps/reporting/services/data/inventory.py
from datetime import timedelta

from django.db.models import Count, F, Q, Sum
from django.db.models.functions import TruncDay
from django.utils import timezone

from apps.reporting.services.data._common import date_bounds, decimal_str, tenant_or_none

__all__ = [
    "get_balances", "get_balances_by_warehouse", "get_balances_by_product", "get_balances_with_stock",
    "get_out_of_stock_balances", "get_low_stock_balances", "get_available_vs_reserved", "get_balances_summary",
    "get_movements", "get_movements_inbound", "get_movements_outbound", "get_movements_neutral",
    "get_movements_by_type", "get_movements_by_direction", "get_movements_by_reference_type",
    "get_movements_by_reason", "get_movement_volume_by_day", "get_movement_volume_by_product",
    "get_movement_volume_by_warehouse", "get_recent_movements", "get_movements_summary",
    "get_reservations", "get_active_reservations", "get_committed_reservations", "get_expired_reservations",
    "get_expiring_reservations", "get_reservations_by_status", "get_reservations_by_reference_type",
    "get_reservations_summary",
    "get_transfers", "get_transfers_by_status", "get_transfers_in_transit", "get_transfers_completed",
    "get_transfers_by_route", "get_transfer_volume_by_day", "get_transfers_summary",
    "get_adjustments", "get_adjustments_by_status", "get_adjustments_by_reason", "get_adjustments_posted",
    "get_adjustments_pending", "get_adjustment_volume_by_day", "get_adjustments_summary",
    "get_counts", "get_counts_by_status", "get_counts_with_variance", "get_variance_by_product",
    "get_variance_summary", "get_counts_summary",
    "get_reasons", "get_reasons_by_movement_type", "get_active_reasons", "get_system_reasons",
    "get_custom_reasons", "get_reasons_summary",
    "get_references", "get_claimed_references", "get_unclaimed_references", "get_references_by_type",
    "get_references_summary",
    "get_reconciliation_reports", "get_reconciliation_drift_count", "get_inventory_overview_summary",
]


def _warehouse_ids(scope):
    raw = getattr(scope, "warehouse_ids", None)
    if raw is None:
        return None
    return list(raw)


def _filter_warehouse(qs, scope):
    ids = _warehouse_ids(scope)
    if ids is None:
        return qs
    if not ids:
        return qs.none()
    return qs.filter(warehouse_id__in=ids)


def _balance_qs(scope):
    from apps.inventory.models import StockBalance
    tenant = tenant_or_none(scope)
    if tenant is None:
        return StockBalance.objects.none()
    return _filter_warehouse(StockBalance.objects.for_tenant(tenant).active(), scope)


def _movement_qs(scope):
    from apps.inventory.models import StockMovement
    tenant = tenant_or_none(scope)
    if tenant is None:
        return StockMovement.objects.none()
    return _filter_warehouse(StockMovement.objects.for_tenant(tenant).active(), scope)


def _reservation_qs(scope):
    from apps.inventory.models import StockReservation
    tenant = tenant_or_none(scope)
    if tenant is None:
        return StockReservation.objects.none()
    return _filter_warehouse(StockReservation.objects.for_tenant(tenant).active(), scope)


def _transfer_qs(scope):
    from apps.inventory.models import StockTransfer
    tenant = tenant_or_none(scope)
    if tenant is None:
        return StockTransfer.objects.none()
    qs = StockTransfer.objects.for_tenant(tenant).active()
    ids = _warehouse_ids(scope)
    if ids is not None:
        if not ids:
            return qs.none()
        qs = qs.filter(Q(source_warehouse_id__in=ids) | Q(destination_warehouse_id__in=ids))
    return qs


def _adjustment_qs(scope):
    from apps.inventory.models import StockAdjustment
    tenant = tenant_or_none(scope)
    if tenant is None:
        return StockAdjustment.objects.none()
    return _filter_warehouse(StockAdjustment.objects.for_tenant(tenant).active(), scope)


def _count_qs(scope):
    from apps.inventory.models import StockCount
    tenant = tenant_or_none(scope)
    if tenant is None:
        return StockCount.objects.none()
    return _filter_warehouse(StockCount.objects.for_tenant(tenant).active(), scope)


def _reason_qs(scope):
    from apps.inventory.models import StockMovementReason
    tenant = tenant_or_none(scope)
    if tenant is None:
        return StockMovementReason.objects.none()
    return StockMovementReason.objects.for_tenant(tenant).active()


def _reference_qs(scope):
    from apps.inventory.models import MovementReference
    tenant = tenant_or_none(scope)
    if tenant is None:
        return MovementReference.objects.none()
    return MovementReference.objects.for_tenant(tenant).active()


def get_balances(scope, *, product_id=None, warehouse_id=None, has_stock=None):
    qs = _balance_qs(scope)
    if product_id: qs = qs.filter(product_id=product_id)
    if warehouse_id: qs = qs.filter(warehouse_id=warehouse_id)
    if has_stock is not None:
        qs = qs.filter(quantity_on_hand__gt=0) if has_stock else qs.filter(quantity_on_hand=0)
    return qs.order_by("warehouse_id", "product_id")


def get_balances_by_warehouse(scope):
    return list(_balance_qs(scope).values("warehouse_id").annotate(count=Count("id"), total_on_hand=Sum("quantity_on_hand"), total_reserved=Sum("quantity_reserved")).order_by("warehouse_id"))


def get_balances_by_product(scope):
    return list(_balance_qs(scope).values("product_id").annotate(count=Count("id"), total_on_hand=Sum("quantity_on_hand"), total_reserved=Sum("quantity_reserved")).order_by("product_id"))


def get_balances_with_stock(scope):
    return _balance_qs(scope).filter(quantity_on_hand__gt=0).order_by("warehouse_id", "product_id")


def get_out_of_stock_balances(scope):
    return _balance_qs(scope).filter(quantity_on_hand=0).order_by("warehouse_id", "product_id")


def get_low_stock_balances(scope, *, threshold=0):
    return _balance_qs(scope).filter(quantity_on_hand__gt=0, quantity_on_hand__lte=threshold).order_by("quantity_on_hand")


def get_available_vs_reserved(scope):
    agg = _balance_qs(scope).aggregate(total_on_hand=Sum("quantity_on_hand"), total_reserved=Sum("quantity_reserved"))
    on_hand = agg["total_on_hand"] or 0
    reserved = agg["total_reserved"] or 0
    available = on_hand - reserved if on_hand > reserved else 0
    return {
        "total_on_hand": decimal_str(on_hand),
        "total_reserved": decimal_str(reserved),
        "total_available": decimal_str(available),
        "reservation_rate_pct": round((reserved / on_hand) * 100, 2) if on_hand else 0.0,
    }


def get_balances_summary(scope):
    agg = _balance_qs(scope).aggregate(
        total_balances=Count("id"),
        with_stock=Count("id", filter=Q(quantity_on_hand__gt=0)),
        out_of_stock=Count("id", filter=Q(quantity_on_hand=0)),
        total_on_hand=Sum("quantity_on_hand"),
        total_reserved=Sum("quantity_reserved"),
    )
    on_hand = agg["total_on_hand"] or 0
    reserved = agg["total_reserved"] or 0
    return {
        "total_balances": agg["total_balances"] or 0,
        "with_stock": agg["with_stock"] or 0,
        "out_of_stock": agg["out_of_stock"] or 0,
        "total_on_hand": decimal_str(on_hand),
        "total_reserved": decimal_str(reserved),
        "total_available": decimal_str(on_hand - reserved if on_hand > reserved else 0),
    }


def get_movements(scope, *, product_id=None, warehouse_id=None, movement_type=None, direction=None, reference_type=None, reason_id=None, days=None):
    qs = _movement_qs(scope)
    if product_id: qs = qs.filter(product_id=product_id)
    if warehouse_id: qs = qs.filter(warehouse_id=warehouse_id)
    if movement_type: qs = qs.filter(movement_type=movement_type)
    if direction: qs = qs.filter(direction=direction)
    if reference_type: qs = qs.filter(reference_type=reference_type)
    if reason_id: qs = qs.filter(reason_id=reason_id)
    if days is not None:
        start, end = date_bounds(scope, days=days)
        qs = qs.filter(occurred_at__gte=start, occurred_at__lte=end)
    return qs.order_by("-occurred_at", "-id")


def get_movements_inbound(scope, *, days=None):
    return get_movements(scope, direction="in", days=days)


def get_movements_outbound(scope, *, days=None):
    return get_movements(scope, direction="out", days=days)


def get_movements_neutral(scope, *, days=None):
    return get_movements(scope, direction="neutral", days=days)


def get_movements_by_type(scope, *, days=30):
    start, end = date_bounds(scope, days=days)
    return list(_movement_qs(scope).filter(occurred_at__gte=start, occurred_at__lte=end).values("movement_type").annotate(count=Count("id"), total_quantity=Sum("quantity")).order_by("-count"))


def get_movements_by_direction(scope, *, days=30):
    start, end = date_bounds(scope, days=days)
    return list(_movement_qs(scope).filter(occurred_at__gte=start, occurred_at__lte=end).values("direction").annotate(count=Count("id"), total_quantity=Sum("quantity")).order_by("direction"))


def get_movements_by_reference_type(scope, *, days=30):
    start, end = date_bounds(scope, days=days)
    return list(_movement_qs(scope).filter(occurred_at__gte=start, occurred_at__lte=end).values("reference_type").annotate(count=Count("id"), total_quantity=Sum("quantity")).order_by("-count"))


def get_movements_by_reason(scope, *, days=30):
    start, end = date_bounds(scope, days=days)
    return list(_movement_qs(scope).filter(occurred_at__gte=start, occurred_at__lte=end, reason__isnull=False).values("reason_id", "reason__code", "reason__label").annotate(count=Count("id"), total_quantity=Sum("quantity")).order_by("-count"))


def get_movement_volume_by_day(scope, *, days=30):
    start, end = date_bounds(scope, days=days)
    qs = _movement_qs(scope).filter(occurred_at__gte=start, occurred_at__lte=end)
    return list(qs.annotate(bucket=TruncDay("occurred_at")).values("bucket").annotate(count=Count("id"), inbound=Sum("quantity", filter=Q(direction="in")), outbound=Sum("quantity", filter=Q(direction="out"))).order_by("bucket"))


def get_movement_volume_by_product(scope, *, days=30, limit=20):
    start, end = date_bounds(scope, days=days)
    return list(_movement_qs(scope).filter(occurred_at__gte=start, occurred_at__lte=end).values("product_id").annotate(count=Count("id"), total_quantity=Sum("quantity")).order_by("-total_quantity")[:limit])


def get_movement_volume_by_warehouse(scope, *, days=30):
    start, end = date_bounds(scope, days=days)
    qs = _movement_qs(scope).filter(occurred_at__gte=start, occurred_at__lte=end)
    return list(qs.values("warehouse_id").annotate(count=Count("id"), inbound=Sum("quantity", filter=Q(direction="in")), outbound=Sum("quantity", filter=Q(direction="out"))).order_by("warehouse_id"))


def get_recent_movements(scope, *, limit=20):
    return list(_movement_qs(scope).order_by("-occurred_at", "-id")[:limit])


def get_movements_summary(scope, *, days=30):
    start, end = date_bounds(scope, days=days)
    agg = _movement_qs(scope).filter(occurred_at__gte=start, occurred_at__lte=end).aggregate(
        total=Count("id"),
        inbound_count=Count("id", filter=Q(direction="in")),
        outbound_count=Count("id", filter=Q(direction="out")),
        neutral_count=Count("id", filter=Q(direction="neutral")),
        inbound_quantity=Sum("quantity", filter=Q(direction="in")),
        outbound_quantity=Sum("quantity", filter=Q(direction="out")),
    )
    return {
        "total": agg["total"] or 0,
        "inbound_count": agg["inbound_count"] or 0,
        "outbound_count": agg["outbound_count"] or 0,
        "neutral_count": agg["neutral_count"] or 0,
        "inbound_quantity": decimal_str(agg["inbound_quantity"]),
        "outbound_quantity": decimal_str(agg["outbound_quantity"]),
    }


def get_reservations(scope, *, product_id=None, warehouse_id=None, status=None, reference_type=None):
    qs = _reservation_qs(scope)
    if product_id: qs = qs.filter(product_id=product_id)
    if warehouse_id: qs = qs.filter(warehouse_id=warehouse_id)
    if status: qs = qs.filter(status=status)
    if reference_type: qs = qs.filter(reference_type=reference_type)
    return qs.order_by("-created_at", "-id")


def get_active_reservations(scope):
    return get_reservations(scope, status="active")


def get_committed_reservations(scope):
    return get_reservations(scope, status="committed")


def get_expired_reservations(scope):
    return get_reservations(scope, status="expired")


def get_expiring_reservations(scope, *, days=3):
    now = timezone.now()
    cutoff = now + timedelta(days=days)
    return _reservation_qs(scope).filter(status="active", expires_at__isnull=False, expires_at__gte=now, expires_at__lte=cutoff).order_by("expires_at")


def get_reservations_by_status(scope):
    return list(_reservation_qs(scope).values("status").annotate(count=Count("id"), total_quantity=Sum("quantity")).order_by("status"))


def get_reservations_by_reference_type(scope):
    return list(_reservation_qs(scope).values("reference_type").annotate(count=Count("id"), total_quantity=Sum("quantity")).order_by("-count"))


def get_reservations_summary(scope):
    agg = _reservation_qs(scope).aggregate(
        total=Count("id"),
        active=Count("id", filter=Q(status="active")),
        committed=Count("id", filter=Q(status="committed")),
        released=Count("id", filter=Q(status="released")),
        expired=Count("id", filter=Q(status="expired")),
        active_quantity=Sum("quantity", filter=Q(status="active")),
    )
    return {
        "total": agg["total"] or 0,
        "active": agg["active"] or 0,
        "committed": agg["committed"] or 0,
        "released": agg["released"] or 0,
        "expired": agg["expired"] or 0,
        "active_quantity": decimal_str(agg["active_quantity"]),
    }


def get_transfers(scope, *, status=None, source_warehouse_id=None, destination_warehouse_id=None, days=None):
    qs = _transfer_qs(scope)
    if status: qs = qs.filter(status=status)
    if source_warehouse_id: qs = qs.filter(source_warehouse_id=source_warehouse_id)
    if destination_warehouse_id: qs = qs.filter(destination_warehouse_id=destination_warehouse_id)
    if days is not None:
        start, end = date_bounds(scope, days=days)
        qs = qs.filter(created_at__gte=start, created_at__lte=end)
    return qs.order_by("-created_at", "-id")


def get_transfers_by_status(scope):
    return list(_transfer_qs(scope).values("status").annotate(count=Count("id")).order_by("status"))


def get_transfers_in_transit(scope):
    return get_transfers(scope, status="in_transit")


def get_transfers_completed(scope, *, days=30):
    start, end = date_bounds(scope, days=days)
    return _transfer_qs(scope).filter(status="completed", completed_at__gte=start, completed_at__lte=end).order_by("-completed_at")


def get_transfers_by_route(scope, *, days=30):
    start, end = date_bounds(scope, days=days)
    return list(_transfer_qs(scope).filter(created_at__gte=start, created_at__lte=end).values("source_warehouse_id", "destination_warehouse_id").annotate(count=Count("id")).order_by("-count"))


def get_transfer_volume_by_day(scope, *, days=30):
    start, end = date_bounds(scope, days=days)
    qs = _transfer_qs(scope).filter(created_at__gte=start, created_at__lte=end)
    return list(qs.annotate(bucket=TruncDay("created_at")).values("bucket").annotate(count=Count("id")).order_by("bucket"))


def get_transfers_summary(scope):
    agg = _transfer_qs(scope).aggregate(
        total=Count("id"),
        draft=Count("id", filter=Q(status="draft")),
        pending=Count("id", filter=Q(status="pending")),
        approved=Count("id", filter=Q(status="approved")),
        in_transit=Count("id", filter=Q(status="in_transit")),
        completed=Count("id", filter=Q(status="completed")),
        cancelled=Count("id", filter=Q(status="cancelled")),
    )
    return {k: (v or 0) for k, v in agg.items()}


def get_adjustments(scope, *, status=None, reason_id=None, warehouse_id=None, days=None):
    qs = _adjustment_qs(scope)
    if status: qs = qs.filter(status=status)
    if reason_id: qs = qs.filter(reason_id=reason_id)
    if warehouse_id: qs = qs.filter(warehouse_id=warehouse_id)
    if days is not None:
        start, end = date_bounds(scope, days=days)
        qs = qs.filter(created_at__gte=start, created_at__lte=end)
    return qs.order_by("-created_at", "-id")


def get_adjustments_by_status(scope):
    return list(_adjustment_qs(scope).values("status").annotate(count=Count("id")).order_by("status"))


def get_adjustments_by_reason(scope, *, days=30):
    start, end = date_bounds(scope, days=days)
    return list(_adjustment_qs(scope).filter(created_at__gte=start, created_at__lte=end).values("reason_id", "reason__code", "reason__label").annotate(count=Count("id")).order_by("-count"))


def get_adjustments_posted(scope, *, days=30):
    start, end = date_bounds(scope, days=days)
    return _adjustment_qs(scope).filter(status="posted", posted_at__gte=start, posted_at__lte=end).order_by("-posted_at")


def get_adjustments_pending(scope):
    return _adjustment_qs(scope).filter(status__in=("pending_approval", "approved")).order_by("-created_at")


def get_adjustment_volume_by_day(scope, *, days=30):
    start, end = date_bounds(scope, days=days)
    qs = _adjustment_qs(scope).filter(created_at__gte=start, created_at__lte=end)
    return list(qs.annotate(bucket=TruncDay("created_at")).values("bucket").annotate(count=Count("id")).order_by("bucket"))


def get_adjustments_summary(scope):
    agg = _adjustment_qs(scope).aggregate(
        total=Count("id"),
        draft=Count("id", filter=Q(status="draft")),
        pending_approval=Count("id", filter=Q(status="pending_approval")),
        approved=Count("id", filter=Q(status="approved")),
        posted=Count("id", filter=Q(status="posted")),
        rejected=Count("id", filter=Q(status="rejected")),
        cancelled=Count("id", filter=Q(status="cancelled")),
    )
    return {k: (v or 0) for k, v in agg.items()}


def get_counts(scope, *, status=None, warehouse_id=None, days=None):
    qs = _count_qs(scope)
    if status: qs = qs.filter(status=status)
    if warehouse_id: qs = qs.filter(warehouse_id=warehouse_id)
    if days is not None:
        start, end = date_bounds(scope, days=days)
        qs = qs.filter(opened_at__gte=start, opened_at__lte=end)
    return qs.order_by("-opened_at", "-id")


def get_counts_by_status(scope):
    return list(_count_qs(scope).values("status").annotate(count=Count("id")).order_by("status"))


def get_counts_with_variance(scope):
    from apps.inventory.models import StockCountLine
    tenant = tenant_or_none(scope)
    if tenant is None:
        return _count_qs(scope).none()
    count_ids = StockCountLine.objects.filter(tenant=tenant, count__in=_count_qs(scope).values_list("id", flat=True)).exclude(variance=0).values_list("count_id", flat=True).distinct()
    return _count_qs(scope).filter(pk__in=count_ids).order_by("-opened_at")


def get_variance_by_product(scope, *, days=30):
    from apps.inventory.models import StockCountLine
    tenant = tenant_or_none(scope)
    if tenant is None:
        return []
    start, end = date_bounds(scope, days=days)
    return list(
        StockCountLine.objects.filter(tenant=tenant, count__opened_at__gte=start, count__opened_at__lte=end)
        .values("product_id")
        .annotate(total_variance=Sum("variance"), positive=Sum("variance", filter=Q(variance__gt=0)), negative=Sum("variance", filter=Q(variance__lt=0)), count=Count("id"))
        .order_by("-count")
    )


def get_variance_summary(scope, *, days=30):
    from apps.inventory.models import StockCountLine
    tenant = tenant_or_none(scope)
    if tenant is None:
        return {"total_lines": 0, "lines_with_variance": 0, "total_positive": 0, "total_negative": 0}
    start, end = date_bounds(scope, days=days)
    agg = StockCountLine.objects.filter(tenant=tenant, count__opened_at__gte=start, count__opened_at__lte=end).aggregate(
        total_lines=Count("id"),
        lines_with_variance=Count("id", filter=~Q(variance=0)),
        total_positive=Sum("variance", filter=Q(variance__gt=0)),
        total_negative=Sum("variance", filter=Q(variance__lt=0)),
    )
    return {
        "total_lines": agg["total_lines"] or 0,
        "lines_with_variance": agg["lines_with_variance"] or 0,
        "total_positive": decimal_str(agg["total_positive"]),
        "total_negative": decimal_str(agg["total_negative"]),
    }


def get_counts_summary(scope):
    agg = _count_qs(scope).aggregate(
        total=Count("id"),
        open=Count("id", filter=Q(status="open")),
        submitted=Count("id", filter=Q(status="submitted")),
        reviewed=Count("id", filter=Q(status="reviewed")),
        posted=Count("id", filter=Q(status="posted")),
        cancelled=Count("id", filter=Q(status="cancelled")),
    )
    return {k: (v or 0) for k, v in agg.items()}


def get_reasons(scope, *, movement_type=None, is_active=None, is_system=None):
    qs = _reason_qs(scope)
    if movement_type: qs = qs.filter(movement_type=movement_type)
    if is_active is not None: qs = qs.filter(is_active=is_active)
    if is_system is not None: qs = qs.filter(is_system=is_system)
    return qs.order_by("code")


def get_reasons_by_movement_type(scope):
    return list(_reason_qs(scope).values("movement_type").annotate(count=Count("id")).order_by("movement_type"))


def get_active_reasons(scope):
    return get_reasons(scope, is_active=True)


def get_system_reasons(scope):
    return get_reasons(scope, is_system=True)


def get_custom_reasons(scope):
    return get_reasons(scope, is_system=False)


def get_reasons_summary(scope):
    agg = _reason_qs(scope).aggregate(
        total=Count("id"),
        active=Count("id", filter=Q(is_active=True)),
        inactive=Count("id", filter=Q(is_active=False)),
        system=Count("id", filter=Q(is_system=True)),
        custom=Count("id", filter=Q(is_system=False)),
    )
    return {k: (v or 0) for k, v in agg.items()}


def get_references(scope, *, reference_type=None, claimed=None):
    qs = _reference_qs(scope)
    if reference_type: qs = qs.filter(reference_type=reference_type)
    if claimed is not None: qs = qs.filter(claimed_at__isnull=False) if claimed else qs.filter(claimed_at__isnull=True)
    return qs.order_by("-created_at", "-id")


def get_claimed_references(scope):
    return get_references(scope, claimed=True)


def get_unclaimed_references(scope):
    return get_references(scope, claimed=False)


def get_references_by_type(scope):
    return list(_reference_qs(scope).values("reference_type").annotate(count=Count("id")).order_by("-count"))


def get_references_summary(scope):
    agg = _reference_qs(scope).aggregate(total=Count("id"), claimed=Count("id", filter=Q(claimed_at__isnull=False)), unclaimed=Count("id", filter=Q(claimed_at__isnull=True)))
    return {k: (v or 0) for k, v in agg.items()}


def get_reconciliation_reports(scope, *, days=30):
    from apps.common.models import AuditEvent
    tenant = tenant_or_none(scope)
    if tenant is None:
        return AuditEvent.objects.none()
    start, end = date_bounds(scope, days=days)
    return AuditEvent.objects.filter(tenant=tenant, action="post", target_type="inventory.reconciliation", created_at__gte=start, created_at__lte=end).order_by("-created_at", "-id")


def get_reconciliation_drift_count(scope, *, days=30):
    reports = get_reconciliation_reports(scope, days=days)
    drift = sum(1 for event in reports if (event.metadata or {}).get("violation_count", 0) > 0)
    return {"total_reports": reports.count(), "reports_with_drift": drift}


def get_inventory_overview_summary(scope, *, days=30):
    return {
        "balances": get_balances_summary(scope),
        "movements": get_movements_summary(scope, days=days),
        "reservations": get_reservations_summary(scope),
        "transfers": get_transfers_summary(scope),
        "adjustments": get_adjustments_summary(scope),
        "counts": get_counts_summary(scope),
        "reasons": get_reasons_summary(scope),
        "references": get_references_summary(scope),
        "available_vs_reserved": get_available_vs_reserved(scope),
    }