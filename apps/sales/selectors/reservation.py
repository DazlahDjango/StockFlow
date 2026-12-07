# apps/sales/selectors/reservation.py

from apps.sales.access.assertions import SalesAssertions
from apps.sales.access.policies import SalesPolicyCode
from apps.sales.access.scoping import SalesScoping
from apps.sales.constants import ReservationStatus
from apps.sales.exceptions import ReservationNotFound
from apps.sales.models import Reservation
from apps.sales.selectors.base import SalesSelector

__all__ = ["ReservationSelector"]


class ReservationSelector:
    @staticmethod
    def _qs(actor):
        SalesSelector.assert_tenant(actor)
        qs = Reservation.objects.for_tenant(actor.tenant_id).active()
        return SalesScoping.reservation_queryset(qs, actor)

    @staticmethod
    def list_reservations(*, actor, filters=None):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.RESERVATION_VIEW)
        qs = ReservationSelector._qs(actor)
        filters = filters or {}
        if filters.get("order_id"):
            qs = qs.by_order_id(filters["order_id"])
        if filters.get("line_id"):
            qs = qs.by_line_id(filters["line_id"])
        if filters.get("product_id"):
            qs = qs.by_product_id(filters["product_id"])
        if filters.get("status"):
            qs = qs.by_status(filters["status"])
        if filters.get("active_only"):
            qs = qs.active()
        if filters.get("expiring_before"):
            qs = qs.expiring_before(filters["expiring_before"])
        return qs.with_full_detail().order_by("expires_at")

    @staticmethod
    def get_reservation(*, actor, reservation_id):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.RESERVATION_VIEW)
        reservation = ReservationSelector._qs(actor).with_full_detail().filter(pk=reservation_id).first()
        if reservation is None:
            raise ReservationNotFound("Reservation not found.")
        SalesAssertions.assert_reservation_in_tenant(actor, reservation)
        return reservation

    @staticmethod
    def get_active_for_order(*, actor, order_id):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.RESERVATION_VIEW)
        return ReservationSelector._qs(actor).by_order_id(order_id).filter(status__in=[ReservationStatus.ACTIVE, ReservationStatus.PARTIALLY_CONSUMED])

    @staticmethod
    def get_expiring(*, actor, moment):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.RESERVATION_VIEW)
        return ReservationSelector._qs(actor).expiring_before(moment).with_full_detail()