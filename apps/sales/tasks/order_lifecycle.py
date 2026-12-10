# apps/sales/tasks/order_lifecycle.py

from datetime import timedelta

from celery import shared_task
from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from apps.sales.constants import SalesOrderStatus
from apps.sales.models import SalesOrder
from apps.sales.services.order.order_status_transition import OrderStatusTransitionService
from apps.sales.services.sales_audit.sales_audit import SalesAudit
from apps.tenants.models import Tenant


@shared_task(bind=True, name="apps.sales.tasks.order_lifecycle.expire_due_orders", max_retries=3, default_retry_delay=120)
def expire_due_orders(self, tenant_id=None, batch_size=500):
    tenants = Tenant.objects.active().filter(is_deleted=False)
    if tenant_id is not None:
        tenants = tenants.filter(pk=tenant_id)
    now = timezone.now()
    totals = {"tenants": 0, "expired": 0}
    for tenant in tenants:
        try:
            expired_qs = SalesOrder.objects.for_tenant(tenant.pk).filter(
                status__in=[SalesOrderStatus.CONFIRMED, SalesOrderStatus.PARTIALLY_RESERVED, SalesOrderStatus.RESERVED],
                expires_at__isnull=False,
                expires_at__lt=now,
            ).active()[:batch_size]
            with transaction.atomic():
                for order in expired_qs.select_for_update():
                    try:
                        OrderStatusTransitionService.transition(
                            order=order,
                            target=SalesOrderStatus.EXPIRED,
                            actor=None,
                            event_code="sales.order_expired",
                        )
                        SalesAudit.record_order(order=order, actor=None, event_code="sales.order_expired", metadata={"trigger": "expiry_task"})
                        totals["expired"] += 1
                    except Exception:
                        continue
        except Exception as exc:
            if self.request.retries < self.max_retries:
                raise self.retry(exc=exc)
            continue
        totals["tenants"] += 1
    return totals


@shared_task(bind=True, name="apps.sales.tasks.order_lifecycle.reconcile_order_state", max_retries=2, default_retry_delay=300)
def reconcile_order_state(self, tenant_id=None, batch_size=500):
    tenants = Tenant.objects.active().filter(is_deleted=False)
    if tenant_id is not None:
        tenants = tenants.filter(pk=tenant_id)
    discrepancies = []
    for tenant in tenants:
        try:
            candidates = SalesOrder.objects.for_tenant(tenant.pk).open().active()[:batch_size]
            for order in candidates:
                lines = order.lines.active()
                total_lines = lines.count()
                if total_lines == 0:
                    discrepancies.append({"order_id": str(order.pk), "reason": "no_active_lines"})
                    continue
                all_dispatched = lines.exclude(status="dispatched").count() == 0
                if all_dispatched and order.status not in {SalesOrderStatus.DISPATCHED, SalesOrderStatus.COMPLETED}:
                    discrepancies.append({"order_id": str(order.pk), "reason": "all_lines_dispatched_but_order_open"})
                all_cancelled = lines.exclude(status="cancelled").count() == 0
                if all_cancelled and order.status != SalesOrderStatus.CANCELLED:
                    discrepancies.append({"order_id": str(order.pk), "reason": "all_lines_cancelled_but_order_open"})
        except Exception as exc:
            if self.request.retries < self.max_retries:
                raise self.retry(exc=exc)
            continue
    return {"discrepancies": discrepancies, "count": len(discrepancies)}


@shared_task(bind=True, name="apps.sales.tasks.order_lifecycle.expire_reservation_ttl_for_order")
def expire_reservation_ttl_for_order(self, order_id):
    if not order_id:
        raise ValueError("order_id is required.")
    try:
        order_id = SalesOrder._meta.pk.to_python(order_id)
    except (TypeError, ValueError, ValidationError):
        order = None
    else:
        order = SalesOrder.all_objects.filter(pk=order_id).first()
    if order is None:
        return {"order_id": str(order_id), "status": "not_found"}
    from apps.sales.constants import ReservationStatus
    from apps.sales.models import Reservation
    from apps.sales.services.reservation.reservation_expiry import ReservationExpiryService

    reservations = Reservation.objects.for_tenant(order.tenant_id).filter(
        order=order,
        status__in=[ReservationStatus.ACTIVE, ReservationStatus.PARTIALLY_CONSUMED],
        expires_at__isnull=False,
        expires_at__lt=timezone.now(),
    ).active()
    expired = [
        ReservationExpiryService.expire_reservation(reservation=reservation, actor=None)
        for reservation in reservations
    ]
    return {"order_id": str(order_id), "expired": len(expired)}