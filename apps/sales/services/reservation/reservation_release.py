# apps/sales/services/reservation/reservation_release.py

from decimal import Decimal

from django.db import transaction
from django.utils import timezone

from apps.inventory.models import StockReservation as InventoryStockReservation
from apps.inventory.services.availability import ReservationService as InventoryReservationService
from apps.sales.access.assertions import SalesAssertions
from apps.sales.access.policies import SalesPolicyCode
from apps.sales.constants import (
    ReservationStatus,
    SalesEventType,
    SalesOrderStatus,
)
from apps.sales.exceptions import (
    InventoryIntegrationError,
    ReservationAlreadyReleased,
    ReservationConsumed,
)
from apps.sales.models import Reservation
from apps.sales.services.reservation.reservation_policy import ReservationPolicyService
from apps.sales.services.sales_audit.sales_audit import SalesAudit

__all__ = ["ReservationReleaseService"]


class ReservationReleaseService:
    @staticmethod
    def _reconcile_line(line):
        remaining = Decimal(str(line.quantity_reserved or 0))
        if remaining <= 0:
            line.status = "pending"
        elif remaining >= Decimal(str(line.quantity_ordered or 0)):
            line.status = "reserved"
        else:
            line.status = "partially_reserved"

    @staticmethod
    def _release_inventory(*, actor, reservation, request=None):
        if reservation.stock_reservation_id is None:
            return
        inventory_reservation = InventoryStockReservation.objects.for_tenant(reservation.tenant_id).filter(pk=reservation.stock_reservation_id).first()
        if inventory_reservation is None:
            return
        try:
            InventoryReservationService.release_reservation(reservation=inventory_reservation, actor=actor, metadata={"sales_reservation_id": str(reservation.pk)})
        except Exception as exc:
            raise InventoryIntegrationError("Failed to release the inventory reservation.", details={"reason": str(exc)}) from exc

    @staticmethod
    @transaction.atomic
    def release_reservation(*, actor, reservation, quantity=None, request=None, reason="manual_release"):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.RESERVATION_RELEASE)
        SalesAssertions.assert_reservation_in_tenant(actor, reservation)
        if reservation is None:
            return None
        if reservation.status == ReservationStatus.CONSUMED:
            raise ReservationConsumed("Reservation is already consumed.")
        if reservation.status in {ReservationStatus.RELEASED, ReservationStatus.EXPIRED, ReservationStatus.CANCELLED}:
            raise ReservationAlreadyReleased("Reservation is already terminal.")

        remaining = ReservationPolicyService.remaining_quantity(reservation)
        release_quantity = Decimal(str(quantity)) if quantity is not None else remaining
        if release_quantity <= 0:
            raise ReservationAlreadyReleased("Reservation has no remaining quantity to release.")
        if release_quantity > remaining:
            release_quantity = remaining

        if release_quantity < remaining:
            raise ReservationAlreadyReleased("Partial release of a single reservation is not supported; release the full reservation.")

        ReservationReleaseService._release_inventory(actor=actor, reservation=reservation, request=request)

        reservation.quantity_released = (reservation.quantity_released or Decimal("0")) + release_quantity
        reservation.released_at = timezone.now()
        reservation.release_reason = reason or ""
        reservation.status = ReservationStatus.RELEASED
        reservation.updated_by_id = actor.user_id
        reservation.save(update_fields=["quantity_released", "released_at", "release_reason", "status", "updated_by", "updated_at"])

        line = reservation.line
        line.quantity_reserved = max((line.quantity_reserved or Decimal("0")) - release_quantity, Decimal("0"))
        ReservationReleaseService._reconcile_line(line)
        line.updated_by_id = actor.user_id
        line.save(update_fields=["quantity_reserved", "status", "updated_by", "updated_at"])

        order = reservation.order
        if order.lines.active().filter(status__in=["reserved", "partially_reserved"]).count() == 0:
            if order.status in {SalesOrderStatus.PARTIALLY_RESERVED, SalesOrderStatus.RESERVED}:
                order.status = SalesOrderStatus.CONFIRMED
                order.updated_by_id = actor.user_id
                order.save(update_fields=["status", "updated_by", "updated_at"])

        SalesAudit.record_reservation(reservation=reservation, actor=actor.user_id, event_code=SalesEventType.RESERVATION_RELEASED, metadata={"reason": reason or "", "quantity": str(release_quantity)}, request=request)
        return reservation

    @staticmethod
    @transaction.atomic
    def release_order_reservations(*, actor, order, request=None, reason="order_cancelled"):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.RESERVATION_RELEASE)
        SalesAssertions.assert_order_in_tenant(actor, order)
        released = []
        active = Reservation.objects.for_tenant(actor.tenant_id).filter(order=order, status__in=[ReservationStatus.ACTIVE, ReservationStatus.PARTIALLY_CONSUMED]).active()
        for reservation in active:
            try:
                released.append(ReservationReleaseService.release_reservation(actor=actor, reservation=reservation, request=request, reason=reason))
            except ReservationAlreadyReleased:
                continue
        return released

    @staticmethod
    @transaction.atomic
    def release_line_reservations(*, actor, line, request=None, reason="line_released"):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.RESERVATION_RELEASE)
        SalesAssertions.assert_order_line_in_tenant(actor, line)
        released = []
        active = Reservation.objects.for_tenant(actor.tenant_id).filter(line=line, status__in=[ReservationStatus.ACTIVE, ReservationStatus.PARTIALLY_CONSUMED]).active()
        for reservation in active:
            try:
                released.append(ReservationReleaseService.release_reservation(actor=actor, reservation=reservation, request=request, reason=reason))
            except ReservationAlreadyReleased:
                continue
        return released