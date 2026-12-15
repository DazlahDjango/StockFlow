# apps/reporting/api/permissions.py
from apps.accounts.api.permissions import BaseAPIPermission, IsAuthenticated
from apps.accounts.access.assertions import Assertions as AccountAssertions
from apps.reporting.exceptions import (
    ReportingPermissionDenied,
    ReportingReportNotFound,
    ReportingScopeDenied,
    ReportingTenantMismatch,
    ReportingWarehouseScopeDenied,
)
from apps.reporting.services.access.warehouse_scope import resolve_actor_warehouse_ids

__all__ = [
    "IsReportingAuthenticated",
    "HasReportScope",
    "HasReportingScope",
    "ReportingBasePermission",
    "ReportingPolicyPermission",
    "ReportingReportKeyPermission",
    "ReportingDashboardPermission",
    "ReportingPanelPermission",
    "ReportingInventoryPermission",
    "ReportingStockPermission",
    "ReportingProcurementPermission",
    "ReportingSalesPermission",
    "ReportingSuppliersPermission",
    "ReportingWarehousePermission",
    "ReportingActivityPermission",
    "ReportingMovementPermission",
    "ReportingSavedReportPermission",
    "ReportingSavedReportOwnerPermission",
    "ReportingExportCreatePermission",
    "ReportingExportViewPermission",
    "ReportingExportDownloadPermission",
    "ReportingExportOwnerPermission",
    "ReportingExportJobOwnerPermission",
    "ReportingSnapshotPermission",
    "ReportingAggregatePermission",
    "ReportingAdminPermission",
]


class IsReportingAuthenticated(IsAuthenticated):
    code = "reporting_not_authenticated"
    message = "Authentication is required for reporting endpoints."


class HasReportScope(BaseAPIPermission):
    code = "reporting_scope_missing"
    message = "A report scope is required."

    def has_permission(self, request, view):
        scope = getattr(request, "report_scope", None)
        if scope is None or getattr(scope, "tenant", None) is None:
            return self.deny(code="reporting_scope_missing", message="A report scope is required.")
        return True


class HasReportingScope(HasReportScope):
    pass


class ReportingBasePermission(BaseAPIPermission):
    policy_code = None
    code = "reporting_permission_denied"
    message = "You do not have permission to perform this reporting action."

    def has_permission(self, request, view):
        actor = self.resolve_actor(request)
        if actor is None or not getattr(actor, "is_authenticated", False) or not getattr(actor, "user_id", None):
            return self.deny(code="reporting_not_authenticated", message="Authentication is required for reporting endpoints.")
        scope = getattr(request, "report_scope", None)
        if scope is None or getattr(scope, "tenant", None) is None:
            return self.deny(code="reporting_scope_missing", message="A report scope is required.")
        actor_tenant_id = getattr(actor, "tenant_id", None)
        if actor_tenant_id is not None and str(actor_tenant_id) != str(scope.tenant_id):
            return self.deny(code="reporting_tenant_mismatch", message="Actor tenant does not match report scope tenant.")
        assigned = resolve_actor_warehouse_ids(actor, scope.tenant_id)
        if assigned is not None:
            allowed = frozenset(int(w) for w in assigned)
            scope_ids = getattr(scope, "warehouse_ids", None)
            if scope_ids is None:
                return self.deny(code="reporting_warehouse_scope_denied", message="Actor is warehouse-scoped; scope must specify warehouse_ids.")
            if not frozenset(int(w) for w in scope_ids).issubset(allowed):
                return self.deny(code="reporting_warehouse_scope_denied", message="Report scope requests warehouses outside the actor's assignment.")
        policy_code = self.get_policy_code(view)
        if policy_code:
            try:
                AccountAssertions.assert_policy(actor, policy_code)
            except Exception:
                return self.deny(code="reporting_policy_denied", message=f"Actor is not permitted for policy {policy_code!r}.")
        return True

    def get_policy_code(self, view):
        return self.policy_code or getattr(view, "reporting_policy_code", None)


class ReportingPolicyPermission(ReportingBasePermission):
    def __init__(self, policy_code=None):
        self.policy_code = policy_code

    def get_policy_code(self, view):
        return self.policy_code or getattr(view, "reporting_policy_code", None)


class ReportingReportKeyPermission(ReportingBasePermission):
    code = "reporting_report_key_denied"
    message = "Report key is not registered or not permitted for this actor."

    def has_permission(self, request, view):
        if not super().has_permission(request, view):
            return False
        report_key = self.get_report_key(request, view)
        if not report_key:
            return True
        from apps.reporting.access.report_registry import ReportRegistry
        if not ReportRegistry.has(report_key):
            raise ReportingReportNotFound(
                f"Unknown report key: {report_key!r}.",
                details={"report_key": report_key},
            )
        definition = ReportRegistry.get(report_key)
        actor = self.resolve_actor(request)
        try:
            AccountAssertions.assert_policy(actor, definition.permission)
        except Exception:
            return self.deny(code="reporting_report_key_denied", message=f"Actor is not permitted to view report {report_key!r}.")
        return True

    def get_report_key(self, request, view):
        view_key = getattr(view, "report_key", None)
        if view_key:
            return view_key
        query_key = request.query_params.get("report_key")
        if query_key:
            return query_key
        data = getattr(request, "data", None)
        if isinstance(data, dict) and data.get("report_key"):
            return data["report_key"]
        parser_context = getattr(request, "parser_context", None)
        if isinstance(parser_context, dict):
            kwargs = parser_context.get("kwargs") or {}
            if kwargs.get("report_key"):
                return kwargs["report_key"]
        return None


class ReportingDashboardPermission(ReportingBasePermission):
    policy_code = "reporting.dashboard.view"


class ReportingPanelPermission(ReportingBasePermission):
    policy_code = "reporting.dashboard.view"


class ReportingInventoryPermission(ReportingBasePermission):
    policy_code = "reporting.inventory.view"


class ReportingStockPermission(ReportingBasePermission):
    policy_code = "reporting.stock.view"


class ReportingProcurementPermission(ReportingBasePermission):
    policy_code = "reporting.procurement.view"


class ReportingSalesPermission(ReportingBasePermission):
    policy_code = "reporting.sales.view"


class ReportingSuppliersPermission(ReportingBasePermission):
    policy_code = "reporting.suppliers.view"


class ReportingWarehousePermission(ReportingBasePermission):
    policy_code = "reporting.warehouse.view"


class ReportingActivityPermission(ReportingBasePermission):
    policy_code = "reporting.activity.view"


class ReportingMovementPermission(ReportingBasePermission):
    policy_code = "reporting.movement.view"


class ReportingSavedReportPermission(ReportingBasePermission):
    policy_code = "reporting.saved_report.view"


class ReportingSavedReportOwnerPermission(ReportingBasePermission):
    policy_code = "reporting.saved_report.view"

    def has_object_permission(self, request, view, obj):
        if not self.has_permission(request, view):
            return False
        actor = self.resolve_actor(request)
        owner_id = getattr(obj, "owner_id", None)
        if owner_id is None:
            return True
        if str(owner_id) != str(getattr(actor, "user_id", "")):
            return self.deny(code="reporting_saved_report_owner_only", message="Only the owner may perform this action on the saved report.")
        return True


class ReportingExportCreatePermission(ReportingBasePermission):
    policy_code = "reporting.export.create"


class ReportingExportViewPermission(ReportingBasePermission):
    policy_code = "reporting.export.view"


class ReportingExportDownloadPermission(ReportingBasePermission):
    policy_code = "reporting.export.download"


class ReportingExportOwnerPermission(ReportingBasePermission):
    policy_code = "reporting.export.view"

    def has_object_permission(self, request, view, obj):
        if not self.has_permission(request, view):
            return False
        actor = self.resolve_actor(request)
        requester_id = getattr(obj, "requested_by_id", None)
        if requester_id is None:
            return True
        if str(requester_id) != str(getattr(actor, "user_id", "")):
            return self.deny(code="reporting_export_owner_only", message="Only the requester may perform this action on the export job.")
        return True


class ReportingExportJobOwnerPermission(ReportingExportOwnerPermission):
    pass


class ReportingSnapshotPermission(ReportingBasePermission):
    policy_code = "reporting.snapshot.view"


class ReportingAggregatePermission(ReportingBasePermission):
    policy_code = "reporting.aggregate.view"


class ReportingAdminPermission(ReportingBasePermission):
    policy_code = "reporting.admin.configure"