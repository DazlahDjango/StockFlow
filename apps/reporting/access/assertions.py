# apps/reporting/access/assertions.py
from apps.accounts.access.assertions import Assertions as AccountAssertions

from apps.reporting.access.report_scope import ReportScope, ReportScopeError
from apps.reporting.exceptions import ReportingPermissionDenied

__all__ = ["ReportingAssertions"]


class ReportingAssertions:
    @staticmethod
    def assert_tenant(actor, tenant_id):
        AccountAssertions.assert_same_tenant(actor, tenant_id)
        return actor

    @staticmethod
    def assert_scope(scope):
        if scope is None:
            raise ReportingPermissionDenied("A ReportScope is required.")
        if getattr(scope, "tenant", None) is None:
            raise ReportingPermissionDenied("ReportScope is missing tenant context.")
        return scope

    @staticmethod
    def assert_tenant_context(actor, scope):
        ReportingAssertions.assert_scope(scope)
        if actor is not None:
            tenant_id = getattr(actor, "tenant_id", None)
            if tenant_id is not None and str(tenant_id) != str(scope.tenant_id):
                raise ReportingPermissionDenied("Actor tenant does not match report scope tenant.")
        return scope

    @staticmethod
    def assert_warehouse_scope(actor, scope):
        from apps.reporting.services.access.warehouse_scope import resolve_actor_warehouse_ids
        ReportingAssertions.assert_scope(scope)
        assigned_ids = resolve_actor_warehouse_ids(actor, scope.tenant_id) if actor is not None else None
        if assigned_ids is not None:
            allowed = frozenset(int(w) for w in assigned_ids)
            if scope.warehouse_ids is None:
                raise ReportingPermissionDenied("Actor is warehouse-scoped; scope must specify warehouse_ids.")
            if not scope.warehouse_ids.issubset(allowed):
                raise ReportingPermissionDenied("Report scope requests warehouses outside the actor's assignment.")
        return scope

    @staticmethod
    def assert_actor_can_view(actor, scope):
        ReportingAssertions.assert_tenant_context(actor, scope)
        ReportingAssertions.assert_warehouse_scope(actor, scope)
        return actor

    @staticmethod
    def assert_report_accessible(actor, scope, policy_code):
        ReportingAssertions.assert_actor_can_view(actor, scope)
        AccountAssertions.assert_policy(actor, policy_code)
        return actor

    @staticmethod
    def assert_export_allowed(actor, scope):
        ReportingAssertions.assert_actor_can_view(actor, scope)
        AccountAssertions.assert_policy(actor, "reporting.export.create")
        return actor

    @staticmethod
    def assert_saved_report_owner(actor, saved_report):
        if saved_report is None:
            raise ReportingPermissionDenied("Saved report is required.")
        if actor is None or getattr(actor, "user_id", None) is None:
            raise ReportingPermissionDenied("Authentication required.")
        if str(getattr(saved_report, "owner_id", "")) != str(getattr(actor, "user_id", "")):
            raise ReportingPermissionDenied("Only the owner may modify this saved report.")
        return actor

    @staticmethod
    def assert_export_job_owner(actor, export_job):
        if export_job is None:
            raise ReportingPermissionDenied("Export job is required.")
        if actor is None or getattr(actor, "user_id", None) is None:
            raise ReportingPermissionDenied("Authentication required.")
        if str(getattr(export_job, "requested_by_id", "")) != str(getattr(actor, "user_id", "")):
            raise ReportingPermissionDenied("Only the requester may perform this action on the export job.")
        return actor

    @staticmethod
    def assert_snapshot_reconciled(scope, require_reconciled=True):
        ReportingAssertions.assert_scope(scope)
        return scope