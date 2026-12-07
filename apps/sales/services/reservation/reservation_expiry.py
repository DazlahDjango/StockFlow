# apps/sales/services/reservation/reservation_expiry.py

from decimal import Decimal

from django.db import transaction
from django.utils import timezone

from apps.inventory.models import StockReservation as InventoryStockReservation
from apps.inventory.services.availability import ReservationService as InventoryReservationService
from apps.sales.constants import (
    SALES_RESERVATION_EXPIRY_BATCH_SIZE,
    ReservationStatus,
    SalesEventType,
)
from apps.sales.exceptions import InventoryIntegrationError
from apps.sales.models import Reservation
from apps.sales.services.sales_audit.sales_audit import SalesAudit

__all__ = ["ReservationExpiryService"]


class ReservationExpiryService:
    @staticmethod
    def _expire_inventory(*, actor, reservation, request=None):
        if reservation.stock_reservation_id is None:
            return
        inventory_reservation = InventoryStockReservation.objects.for_tenant(reservation.tenant_id).filter(pk=reservation.stock_reservation_id).first()
        if inventory_reservation is None:
            return
        try:
            InventoryReservationService.expire_reservation(reservation=inventory_reservation, actor=actor, metadata={"sales_reservation_id": str(reservation.pk)})
        except Exception as exc:
            raise InventoryIntegrationError("Failed to expire the inventory reservation.", details={"reason": str(exc)}) from exc

    @staticmethod
    def _expire_one(*, reservation, actor=None, request=None):
        before_status = reservation.status
        ReservationExpiryService._expire_inventory(actor=actor, reservation=reservation, request=request)
        reservation.status = ReservationStatus.EXPIRED
        reservation.released_at = timezone.now()
        reservation.release_reason = "ttl_expired"
        reservation.updated_by_id = getattr(actor, "user_id", None)
        reservation.save(update_fields=["status", "released_at", "release_reason", "updated_by", "updated_at"])

        line = reservation.line
        line.quantity_reserved = max((line.quantity_reserved or Decimal("0")) - (reservation.quantity_reserved or Decimal("0")), Decimal("0"))
        if line.quantity_reserved <= 0:
            line.status = "pending"
        elif line.quantity_reserved >= line.quantity_ordered:
            line.status = "reserved"
        else:
            line.status = "partially_reserved"
        line.updated_by_id = getattr(actor, "user_id", None)
        line.save(update_fields=["quantity_reserved", "status", "updated_by", "updated_at"])

        order = reservation.order
        from apps.sales.constants import SalesOrderStatus
        if order.lines.active().filter(status__in=["reserved", "partially_reserved"]).count() == 0:
            if order.status in {SalesOrderStatus.PARTIALLY_RESERVED, SalesOrderStatus.RESERVED}:
                order.status = SalesOrderStatus.CONFIRMED
                order.updated_by_id = getattr(actor, "user_id", None)
                order.save(update_fields=["status", "updated_by", "updated_at"])

        SalesAudit.record_reservation(
            reservation=reservation,
            actor=getattr(actor, "user_id", None),
            event_code=SalesEventType.RESERVATION_EXPIRED,
            metadata={"previous_status": before_status, "trigger": "ttl_expired"},
            request=request,
        )
        return reservation

    @staticmethod
    @transaction.atomic
    def expire_reservations_for_tenant(*, tenant_id, request=None, batch_size=None, actor=None):
        batch = batch_size or SALES_RESERVATION_EXPIRY_BATCH_SIZE
        now = timezone.now()
        expired = []
        qs = Reservation.objects.for_tenant(tenant_id).filter(status__in=[ReservationStatus.ACTIVE, ReservationStatus.PARTIALLY_CONSUMED], expires_at__isnull=False, expires_at__lt=now).active().order_by("expires_at")[:batch]
        for reservation in qs:
            try:
                expired.append(ReservationExpiryService._expire_one(reservation=reservation, actor=actor, request=request))
            except InventoryIntegrationError:
                continue
        return expired

    @staticmethod
    @transaction.atomic
    def expire_reservation(*, reservation, actor=None, request=None):
        if reservation is None:
            return None
        if reservation.status not in {ReservationStatus.ACTIVE, ReservationStatus.PARTIALLY_CONSUMED}:
            return reservation
        return ReservationExpiryService._expire_one(reservation=reservation, actor=actor, request=request)

    @staticmethod
    def count_expired_for_tenant(*, tenant_id):
        now = timezone.now()
        return Reservation.objects.for_tenant(tenant_id).filter(status__in=[ReservationStatus.ACTIVE, ReservationStatus.PARTIALLY_CONSUMED], expires_at__isnull=False, expires_at__lt=now).active().count()