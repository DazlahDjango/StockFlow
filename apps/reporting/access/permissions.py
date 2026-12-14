# apps/reporting/access/permissions.py
from rest_framework.permissions import BasePermission

from apps.accounts.access.actor import ActorResolver
from apps.accounts.access.assertions import Assertions as AccountAssertions
from apps.reporting.access.assertions import ReportingAssertions
from apps.reporting.exceptions import ReportingPermissionDenied

__all__ = [
    "ReportingBasePermission",
    "ReportingTenantPermission",
    "ReportingWarehouseScopePermission",
    "ReportingPolicyPermission",
    "ReportingDashboardPermission",
    "ReportingInventoryPermission",
    "ReportingProcurementPermission",
    "ReportingSalesPermission",
    "ReportingSuppliersPermission",
    "ReportingWarehouseReportingPermission",
    "ReportingActivityPermission",
    "ReportingMovementPermission",
    "ReportingExportPermission",
    "ReportingSavedReportPermission",
    "ReportingSnapshotPermission",
    "ReportingAggregatePermission",
    "ReportingAdminPermission",
]


class ReportingBasePermission(BasePermission):
    policy_code = None

    def has_permission(self, request, view):
        actor = ActorResolver.resolve(request)
        if actor is None or not actor.is_authenticated:
            return False
        scope = getattr(request, "report_scope", None)
        if scope is None:
            return False
        ReportingAssertions.assert_actor_can_view(actor, scope)
        if self.policy_code:
            AccountAssertions.assert_policy(actor, self.policy_code)
        return True


class ReportingTenantPermission(ReportingBasePermission):
    policy_code = None


class ReportingWarehouseScopePermission(ReportingBasePermission):
    policy_code = None


class ReportingPolicyPermission(ReportingBasePermission):
    def __init__(self, policy_code=None):
        self.policy_code = policy_code

    def has_permission(self, request, view):
        code = self.policy_code or getattr(view, "reporting_policy_code", None)
        if not code:
            raise ReportingPermissionDenied("Reporting policy code is not configured for this view.")
        self.policy_code = code
        return super().has_permission(request, view)


class ReportingDashboardPermission(ReportingBasePermission):
    policy_code = "reporting.dashboard.view"


class ReportingInventoryPermission(ReportingBasePermission):
    policy_code = "reporting.inventory.view"


class ReportingProcurementPermission(ReportingBasePermission):
    policy_code = "reporting.procurement.view"


class ReportingSalesPermission(ReportingBasePermission):
    policy_code = "reporting.sales.view"


class ReportingSuppliersPermission(ReportingBasePermission):
    policy_code = "reporting.suppliers.view"


class ReportingWarehouseReportingPermission(ReportingBasePermission):
    policy_code = "reporting.warehouse.view"


class ReportingActivityPermission(ReportingBasePermission):
    policy_code = "reporting.activity.view"


class ReportingMovementPermission(ReportingBasePermission):
    policy_code = "reporting.movement.view"


class ReportingExportPermission(ReportingBasePermission):
    def has_permission(self, request, view):
        actor = ActorResolver.resolve(request)
        if actor is None or not actor.is_authenticated:
            return False
        scope = getattr(request, "report_scope", None)
        if scope is None:
            return False
        ReportingAssertions.assert_export_allowed(actor, scope)
        return True


class ReportingSavedReportPermission(ReportingBasePermission):
    policy_code = "reporting.saved_report.view"


class ReportingSnapshotPermission(ReportingBasePermission):
    policy_code = "reporting.snapshot.view"


class ReportingAggregatePermission(ReportingBasePermission):
    policy_code = "reporting.aggregate.view"


class ReportingAdminPermission(ReportingBasePermission):
    policy_code = "reporting.admin.configure"