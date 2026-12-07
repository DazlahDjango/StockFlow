# apps/sales/api/permissions/policy.py

from apps.sales.access.policies import SalesPolicyCode
from apps.sales.api.permissions.base import SalesBasePermission

__all__ = ["CanViewPolicies", "CanEditPolicies"]


class CanViewPolicies(SalesBasePermission):
    required_policy = SalesPolicyCode.POLICY_VIEW


class CanEditPolicies(SalesBasePermission):
    required_policy = SalesPolicyCode.POLICY_EDIT