# apps/reporting/services/access/guard.py
from apps.accounts.access.assertions import Assertions as AccountAssertions

from apps.reporting.access.assertions import ReportingAssertions
from apps.reporting.exceptions import (
    ReportingPermissionDenied,
    ReportingPolicyNotRegistered,
    ReportingScopeInvalid,
    ReportingTenantMismatch,
    ReportingTenantRequired,
    ReportingWarehouseScopeDenied,
)
from apps.reporting.services.access.warehouse_scope import resolve_actor_warehouse_ids

__all__ = [
    "ReportingGuard",
    "assert_report_access",
    "assert_report_policy",
    "assert_export_access",
    "assert_saved_report_owner",
    "assert_export_job_owner",
    "assert_scope_valid",
]


class ReportingGuard:
    @staticmethod
    def assert_scope(scope):
        if scope is None:
            raise ReportingScopeInvalid("A ReportScope is required.")
        if getattr(scope, "tenant", None) is None:
            raise ReportingTenantRequired("ReportScope is missing tenant context.")
        return scope

    @staticmethod
    def assert_actor(actor):
        if actor is None or not getattr(actor, "is_authenticated", False) or not getattr(actor, "user_id", None):
            raise ReportingPermissionDenied("Authentication required.")
        return actor

    @staticmethod
    def assert_tenant_match(actor, scope):
        ReportingGuard.assert_scope(scope)
        ReportingGuard.assert_actor(actor)
        actor_tenant_id = getattr(actor, "tenant_id", None)
        if actor_tenant_id is not None and str(actor_tenant_id) != str(scope.tenant_id):
            raise ReportingTenantMismatch("Actor tenant does not match report scope tenant.")
        return scope

    @staticmethod
    def assert_warehouse_match(actor, scope):
        ReportingGuard.assert_scope(scope)
        assigned = resolve_actor_warehouse_ids(actor, scope.tenant_id)
        if assigned is None:
            return scope
        allowed = frozenset(int(w) for w in assigned)
        scope_ids = getattr(scope, "warehouse_ids", None)
        if scope_ids is None:
            raise ReportingWarehouseScopeDenied("Actor is warehouse-scoped; scope must specify warehouse_ids.")
        if not frozenset(int(w) for w in scope_ids).issubset(allowed):
            raise ReportingWarehouseScopeDenied("Report scope requests warehouses outside the actor's assignment.")
        return scope

    @staticmethod
    def assert_actor_can_view(actor, scope):
        ReportingGuard.assert_tenant_match(actor, scope)
        ReportingGuard.assert_warehouse_match(actor, scope)
        return actor

    @staticmethod
    def assert_policy(actor, policy_code):
        if not policy_code:
            raise ReportingPolicyNotRegistered("Reporting policy code is required.")
        try:
            AccountAssertions.assert_policy(actor, policy_code)
        except Exception:
            raise ReportingPermissionDenied("Actor is not permitted to perform this reporting action.", details={"policy": policy_code})
        return actor

    @staticmethod
    def assert_report_access(actor, scope, policy_code):
        ReportingGuard.assert_actor_can_view(actor, scope)
        ReportingGuard.assert_policy(actor, policy_code)
        return actor

    @staticmethod
    def assert_export_access(actor, scope):
        ReportingGuard.assert_actor_can_view(actor, scope)
        ReportingGuard.assert_policy(actor, "reporting.export.create")
        return actor

    @staticmethod
    def assert_saved_report_owner(actor, saved_report):
        if saved_report is None:
            raise ReportingPermissionDenied("Saved report is required.")
        ReportingGuard.assert_actor(actor)
        if str(getattr(saved_report, "owner_id", "")) != str(getattr(actor, "user_id", "")):
            raise ReportingPermissionDenied("Only the owner may modify this saved report.")
        return actor

    @staticmethod
    def assert_export_job_owner(actor, export_job):
        if export_job is None:
            raise ReportingPermissionDenied("Export job is required.")
        ReportingGuard.assert_actor(actor)
        if str(getattr(export_job, "requested_by_id", "")) != str(getattr(actor, "user_id", "")):
            raise ReportingPermissionDenied("Only the requester may perform this action on the export job.")
        return actor


def assert_scope_valid(scope):
    return ReportingGuard.assert_scope(scope)


def assert_report_access(actor, scope, policy_code):
    return ReportingGuard.assert_report_access(actor, scope, policy_code)


def assert_report_policy(actor, policy_code):
    return ReportingGuard.assert_policy(actor, policy_code)


def assert_export_access(actor, scope):
    return ReportingGuard.assert_export_access(actor, scope)


def assert_saved_report_owner(actor, saved_report):
    return ReportingGuard.assert_saved_report_owner(actor, saved_report)


def assert_export_job_owner(actor, export_job):
    return ReportingGuard.assert_export_job_owner(actor, export_job)