# apps/sales/api/permissions/fulfilment.py

from apps.sales.access.policies import SalesPolicyCode
from apps.sales.api.permissions.base import SalesBasePermission

__all__ = ["CanViewFulfilments", "CanPickFulfilments", "CanPackFulfilments"]


class CanViewFulfilments(SalesBasePermission):
    required_policy = SalesPolicyCode.FULFILMENT_VIEW


class CanPickFulfilments(SalesBasePermission):
    required_policy = SalesPolicyCode.FULFILMENT_PICK


class CanPackFulfilments(SalesBasePermission):
    required_policy = SalesPolicyCode.FULFILMENT_PACK