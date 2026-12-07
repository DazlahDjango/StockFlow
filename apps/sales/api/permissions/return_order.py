# apps/sales/api/permissions/return_order.py

from apps.sales.access.policies import SalesPolicyCode
from apps.sales.api.permissions.base import SalesBasePermission

__all__ = [
    "CanViewReturns",
    "CanRequestReturns",
    "CanApproveReturns",
    "CanRejectReturns",
    "CanReceiveReturns",
    "CanRestockReturns",
    "CanWriteOffReturns",
]


class CanViewReturns(SalesBasePermission):
    required_policy = SalesPolicyCode.RETURN_VIEW


class CanRequestReturns(SalesBasePermission):
    required_policy = SalesPolicyCode.RETURN_REQUEST


class CanApproveReturns(SalesBasePermission):
    required_policy = SalesPolicyCode.RETURN_APPROVE


class CanRejectReturns(SalesBasePermission):
    required_policy = SalesPolicyCode.RETURN_REJECT


class CanReceiveReturns(SalesBasePermission):
    required_policy = SalesPolicyCode.RETURN_RECEIVE


class CanRestockReturns(SalesBasePermission):
    required_policy = SalesPolicyCode.RETURN_RESTOCK


class CanWriteOffReturns(SalesBasePermission):
    required_policy = SalesPolicyCode.RETURN_WRITE_OFF