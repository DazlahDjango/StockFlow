# apps/sales/api/permissions/reservation.py

from apps.sales.access.policies import SalesPolicyCode
from apps.sales.api.permissions.base import SalesBasePermission

__all__ = [
    "CanViewReservations",
    "CanCreateReservations",
    "CanReleaseReservations",
]


class CanViewReservations(SalesBasePermission):
    required_policy = SalesPolicyCode.RESERVATION_VIEW


class CanCreateReservations(SalesBasePermission):
    required_policy = SalesPolicyCode.RESERVATION_CREATE


class CanReleaseReservations(SalesBasePermission):
    required_policy = SalesPolicyCode.RESERVATION_RELEASE