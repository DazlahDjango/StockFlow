# apps/sales/api/permissions/report.py

from apps.sales.access.policies import SalesPolicyCode
from apps.sales.api.permissions.base import SalesBasePermission

__all__ = ["CanViewReports", "CanExportReports"]


class CanViewReports(SalesBasePermission):
    required_policy = SalesPolicyCode.REPORT_VIEW


class CanExportReports(SalesBasePermission):
    required_policy = SalesPolicyCode.REPORT_EXPORT