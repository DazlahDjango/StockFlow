# apps/sales/api/permissions/order.py

from apps.sales.access.policies import SalesPolicyCode
from apps.sales.api.permissions.base import SalesBasePermission

__all__ = [
    "CanViewOrders",
    "CanCreateOrders",
    "CanEditOrders",
    "CanSubmitOrders",
    "CanApproveOrders",
    "CanRejectOrders",
    "CanConfirmOrders",
    "CanCancelOrders",
    "CanHoldOrders",
    "CanReleaseOrders",
    "CanExportOrders",
    "CanOverridePrice",
    "CanOverrideDiscount",
]


class CanViewOrders(SalesBasePermission):
    required_policy = SalesPolicyCode.ORDER_VIEW


class CanCreateOrders(SalesBasePermission):
    required_policy = SalesPolicyCode.ORDER_CREATE


class CanEditOrders(SalesBasePermission):
    required_policy = SalesPolicyCode.ORDER_EDIT


class CanSubmitOrders(SalesBasePermission):
    required_policy = SalesPolicyCode.ORDER_SUBMIT


class CanApproveOrders(SalesBasePermission):
    required_policy = SalesPolicyCode.ORDER_APPROVE


class CanRejectOrders(SalesBasePermission):
    required_policy = SalesPolicyCode.ORDER_REJECT


class CanConfirmOrders(SalesBasePermission):
    required_policy = SalesPolicyCode.ORDER_CONFIRM


class CanCancelOrders(SalesBasePermission):
    required_policy = SalesPolicyCode.ORDER_CANCEL


class CanHoldOrders(SalesBasePermission):
    required_policy = SalesPolicyCode.ORDER_HOLD


class CanReleaseOrders(SalesBasePermission):
    required_policy = SalesPolicyCode.ORDER_RELEASE


class CanExportOrders(SalesBasePermission):
    required_policy = SalesPolicyCode.ORDER_EXPORT


class CanOverridePrice(SalesBasePermission):
    required_policy = SalesPolicyCode.ORDER_PRICE_OVERRIDE


class CanOverrideDiscount(SalesBasePermission):
    required_policy = SalesPolicyCode.ORDER_DISCOUNT_OVERRIDE