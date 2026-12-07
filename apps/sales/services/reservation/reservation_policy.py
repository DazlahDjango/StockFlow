# apps/sales/services/reservation/reservation_policy.py

from decimal import Decimal

from apps.sales.constants import ReservationPolicy, SalesConfigKey
from apps.sales.exceptions import PolicyNotAllowed, SalesValidationError

__all__ = ["ReservationPolicyService"]


class ReservationPolicyService:
    @staticmethod
    def get_policy_value(actor, key, default=None):
        snapshot = getattr(actor, "sales_policy_snapshot", None) or {}
        raw = snapshot.get(key)
        if isinstance(raw, dict):
            raw = raw.get("value")
        return raw if raw is not None else default

    @staticmethod
    def get_reservation_policy(actor, default=ReservationPolicy.ON_CONFIRM):
        value = ReservationPolicyService.get_policy_value(actor, SalesConfigKey.RESERVATION_POLICY, default=default)
        if value not in ReservationPolicy.values:
            return default
        return value

    @staticmethod
    def get_reservation_ttl_hours(actor, default=24):
        value = ReservationPolicyService.get_policy_value(actor, SalesConfigKey.RESERVATION_TTL_HOURS, default=default)
        try:
            return int(value)
        except (TypeError, ValueError) as exc:
            raise SalesValidationError("Invalid reservation TTL policy.") from exc

    @staticmethod
    def auto_reserve_enabled(actor):
        return bool(ReservationPolicyService.get_policy_value(actor, SalesConfigKey.AUTO_RESERVE, default=False))

    @staticmethod
    def get_policy_for_order(actor, order):
        if order is None:
            return ReservationPolicy.NONE
        policy = order.reservation_policy
        if policy and policy in ReservationPolicy.values:
            return policy
        return ReservationPolicyService.get_reservation_policy(actor)

    @staticmethod
    def should_reserve_on_creation(actor):
        return ReservationPolicyService.get_reservation_policy(actor) == ReservationPolicy.ON_CREATION

    @staticmethod
    def should_reserve_on_approval(actor):
        return ReservationPolicyService.get_reservation_policy(actor) == ReservationPolicy.ON_APPROVAL

    @staticmethod
    def should_reserve_on_confirm(actor):
        return ReservationPolicyService.get_reservation_policy(actor) == ReservationPolicy.ON_CONFIRM

    @staticmethod
    def assert_reservation_allowed(actor):
        if ReservationPolicyService.get_reservation_policy(actor) == ReservationPolicy.NONE:
            raise PolicyNotAllowed("Reservations are disabled by tenant policy.")
        return True

    @staticmethod
    def compute_expiry(actor, *, base_datetime):
        from django.utils import timezone
        ttl_hours = ReservationPolicyService.get_reservation_ttl_hours(actor)
        if ttl_hours <= 0:
            return None
        return base_datetime + timezone.timedelta(hours=ttl_hours)

    @staticmethod
    def remaining_quantity(reservation):
        if reservation is None:
            return Decimal("0")
        reserved = Decimal(str(reservation.quantity_reserved or 0))
        consumed = Decimal(str(reservation.quantity_consumed or 0))
        released = Decimal(str(reservation.quantity_released or 0))
        remaining = reserved - consumed - released
        return remaining if remaining > Decimal("0") else Decimal("0")