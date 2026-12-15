# apps/reporting/tests/unit/test_guard.py
import pytest

from apps.reporting.exceptions import (
    ReportingPermissionDenied,
    ReportingPolicyNotRegistered,
    ReportingScopeInvalid,
    ReportingTenantMismatch,
    ReportingTenantRequired,
    ReportingWarehouseScopeDenied,
)
from apps.reporting.services.access.guard import ReportingGuard

__all__ = []


def _actor(tenant, user_id="1", permissions=frozenset(), is_admin=False, is_owner=False):
    from apps.accounts.access.actor import Actor
    return Actor(
        user_id=str(user_id),
        tenant_id=str(tenant.pk),
        membership_id="1",
        email="test@example.com",
        user_type="tenant",
        permission_codes=frozenset(permissions),
        is_tenant_admin=is_admin,
        is_tenant_owner=is_owner,
    )


def test_assert_scope_none():
    with pytest.raises(ReportingScopeInvalid):
        ReportingGuard.assert_scope(None)


def test_assert_scope_missing_tenant():
    from types import SimpleNamespace
    with pytest.raises(ReportingTenantRequired):
        ReportingGuard.assert_scope(SimpleNamespace(tenant=None))


def test_assert_scope_valid(scope):
    assert ReportingGuard.assert_scope(scope) == scope


def test_assert_actor_none():
    with pytest.raises(ReportingPermissionDenied):
        ReportingGuard.assert_actor(None)


def test_assert_actor_unauthenticated():
    from apps.accounts.access.actor import Actor
    actor = Actor(user_id="1", tenant_id="1", membership_id="1", email="x", user_type="t", is_authenticated=False)
    with pytest.raises(ReportingPermissionDenied):
        ReportingGuard.assert_actor(actor)


def test_assert_actor_missing_user_id():
    from apps.accounts.access.actor import Actor
    actor = Actor(user_id="", tenant_id="1", membership_id="1", email="x", user_type="t")
    with pytest.raises(ReportingPermissionDenied):
        ReportingGuard.assert_actor(actor)


def test_assert_tenant_match_ok(tenant, scope):
    actor = _actor(tenant, is_admin=True)
    assert ReportingGuard.assert_tenant_match(actor, scope) == scope


def test_assert_tenant_match_mismatch(tenant, other_tenant, scope):
    actor = _actor(other_tenant, is_admin=True)
    with pytest.raises(ReportingTenantMismatch):
        ReportingGuard.assert_tenant_match(actor, scope)


def test_assert_warehouse_match_unrestricted_admin(tenant, scope):
    actor = _actor(tenant, is_admin=True)
    assert ReportingGuard.assert_warehouse_match(actor, scope) == scope


def test_assert_warehouse_match_non_admin_without_assignments(tenant, scope):
    actor = _actor(tenant, is_admin=False, is_owner=False)
    with pytest.raises(ReportingWarehouseScopeDenied):
        ReportingGuard.assert_warehouse_match(actor, scope)


def test_assert_warehouse_match_scoped_actor_ok(tenant, scope, owner_user, reporting_warehouse):
    from apps.warehouse.models import UserWarehouseAssignment
    from apps.warehouse.constants import AssignmentRole, AssignmentStatus
    UserWarehouseAssignment.objects.create(
        tenant=tenant, warehouse=reporting_warehouse, user=owner_user,
        role=AssignmentRole.OPERATOR, status=AssignmentStatus.ACTIVE, is_primary=True,
        created_by=owner_user, updated_by=owner_user,
    )
    scope_with_wh = scope.with_warehouses([reporting_warehouse.pk])
    actor = _actor(tenant, user_id=str(owner_user.pk))
    assert ReportingGuard.assert_warehouse_match(actor, scope_with_wh) == scope_with_wh


def test_assert_warehouse_match_scoped_actor_missing_scope_ids(tenant, scope, owner_user, reporting_warehouse):
    from apps.warehouse.models import UserWarehouseAssignment
    from apps.warehouse.constants import AssignmentRole, AssignmentStatus
    UserWarehouseAssignment.objects.create(
        tenant=tenant, warehouse=reporting_warehouse, user=owner_user,
        role=AssignmentRole.OPERATOR, status=AssignmentStatus.ACTIVE, is_primary=True,
        created_by=owner_user, updated_by=owner_user,
    )
    actor = _actor(tenant, user_id=str(owner_user.pk))
    with pytest.raises(ReportingWarehouseScopeDenied):
        ReportingGuard.assert_warehouse_match(actor, scope)


def test_assert_warehouse_match_scoped_actor_out_of_scope(tenant, scope, owner_user, reporting_warehouse, reporting_second_warehouse):
    from apps.warehouse.models import UserWarehouseAssignment
    from apps.warehouse.constants import AssignmentRole, AssignmentStatus
    UserWarehouseAssignment.objects.create(
        tenant=tenant, warehouse=reporting_warehouse, user=owner_user,
        role=AssignmentRole.OPERATOR, status=AssignmentStatus.ACTIVE, is_primary=True,
        created_by=owner_user, updated_by=owner_user,
    )
    scope_with_wh = scope.with_warehouses([reporting_second_warehouse.pk])
    actor = _actor(tenant, user_id=str(owner_user.pk))
    with pytest.raises(ReportingWarehouseScopeDenied):
        ReportingGuard.assert_warehouse_match(actor, scope_with_wh)


def test_assert_actor_can_view_ok(tenant, scope):
    actor = _actor(tenant, is_admin=True)
    assert ReportingGuard.assert_actor_can_view(actor, scope) == actor


def test_assert_policy_empty_code(tenant):
    actor = _actor(tenant, is_admin=True)
    with pytest.raises(ReportingPolicyNotRegistered):
        ReportingGuard.assert_policy(actor, "")


def test_assert_policy_missing_permission(tenant):
    actor = _actor(tenant, permissions=frozenset(), is_admin=True)
    with pytest.raises(ReportingPermissionDenied):
        ReportingGuard.assert_policy(actor, "reporting.dashboard.view")


def test_assert_policy_with_permission(tenant):
    actor = _actor(tenant, permissions=frozenset({"reporting.dashboard.view"}), is_admin=True)
    assert ReportingGuard.assert_policy(actor, "reporting.dashboard.view") == actor


def test_assert_report_access_ok(tenant, scope):
    actor = _actor(tenant, permissions=frozenset({"reporting.dashboard.view"}), is_admin=True)
    assert ReportingGuard.assert_report_access(actor, scope, "reporting.dashboard.view") == actor


def test_assert_export_access_ok(tenant, scope):
    actor = _actor(tenant, permissions=frozenset({"reporting.export.create"}), is_admin=True)
    assert ReportingGuard.assert_export_access(actor, scope) == actor


def test_assert_saved_report_owner_ok(tenant):
    from apps.reporting.tests.factories import SavedReportDefinitionFactory
    saved = SavedReportDefinitionFactory.build(tenant=tenant, owner_id=1)
    actor = _actor(tenant, user_id="1", is_admin=True)
    assert ReportingGuard.assert_saved_report_owner(actor, saved) == actor


def test_assert_saved_report_owner_mismatch(tenant):
    from apps.reporting.tests.factories import SavedReportDefinitionFactory
    saved = SavedReportDefinitionFactory.build(tenant=tenant, owner_id=99)
    actor = _actor(tenant, user_id="1", is_admin=True)
    with pytest.raises(ReportingPermissionDenied):
        ReportingGuard.assert_saved_report_owner(actor, saved)


def test_assert_export_job_owner_ok(tenant):
    from apps.reporting.tests.factories import ReportExportJobFactory
    job = ReportExportJobFactory.build(tenant=tenant, requested_by_id=1)
    actor = _actor(tenant, user_id="1", is_admin=True)
    assert ReportingGuard.assert_export_job_owner(actor, job) == actor


def test_assert_export_job_owner_mismatch(tenant):
    from apps.reporting.tests.factories import ReportExportJobFactory
    job = ReportExportJobFactory.build(tenant=tenant, requested_by_id=99)
    actor = _actor(tenant, user_id="1", is_admin=True)
    with pytest.raises(ReportingPermissionDenied):
        ReportingGuard.assert_export_job_owner(actor, job)