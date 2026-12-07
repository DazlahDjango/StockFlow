# apps/sales/api/permissions/customer.py

from apps.sales.access.policies import SalesPolicyCode
from apps.sales.api.permissions.base import SalesBasePermission

__all__ = [
    "CanViewCustomers",
    "CanCreateCustomers",
    "CanEditCustomers",
    "CanDeleteCustomers",
    "CanBlacklistCustomers",
    "CanExportCustomers",
]


class CanViewCustomers(SalesBasePermission):
    required_policy = SalesPolicyCode.CUSTOMER_VIEW


class CanCreateCustomers(SalesBasePermission):
    required_policy = SalesPolicyCode.CUSTOMER_CREATE


class CanEditCustomers(SalesBasePermission):
    required_policy = SalesPolicyCode.CUSTOMER_EDIT


class CanDeleteCustomers(SalesBasePermission):
    required_policy = SalesPolicyCode.CUSTOMER_DELETE


class CanBlacklistCustomers(SalesBasePermission):
    required_policy = SalesPolicyCode.CUSTOMER_BLACKLIST


class CanExportCustomers(SalesBasePermission):
    required_policy = SalesPolicyCode.CUSTOMER_EXPORT