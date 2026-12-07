# apps/sales/api/permissions/dispatch.py

from apps.sales.access.policies import SalesPolicyCode
from apps.sales.api.permissions.base import SalesBasePermission

__all__ = [
    "CanViewDispatches",
    "CanCreateDispatches",
    "CanConfirmDispatches",
    "CanCancelDispatches",
]


class CanViewDispatches(SalesBasePermission):
    required_policy = SalesPolicyCode.DISPATCH_VIEW


class CanCreateDispatches(SalesBasePermission):
    required_policy = SalesPolicyCode.DISPATCH_CREATE


class CanConfirmDispatches(SalesBasePermission):
    required_policy = SalesPolicyCode.DISPATCH_CONFIRM


class CanCancelDispatches(SalesBasePermission):
    required_policy = SalesPolicyCode.DISPATCH_CANCEL