import pytest


pytestmark = pytest.mark.django_db


def test_assign_user(actor, warehouse, third_user):
    from apps.warehouse.services.assignment import AssignmentLifecycleService
    a = AssignmentLifecycleService.assign(actor, warehouse=warehouse, user=third_user)
    assert a.status == "active"
    assert a.assigned_at is not None


def test_assign_duplicate_raises(actor, warehouse, assignment, owner_user):
    from apps.warehouse.services.assignment import AssignmentLifecycleService
    from apps.warehouse.exceptions import WarehouseAssignmentConflictError
    with pytest.raises(WarehouseAssignmentConflictError):
        AssignmentLifecycleService.assign(actor, warehouse=warehouse, user=owner_user)


def test_assign_primary_demotes_previous(actor, warehouse, owner_user, third_user, assignment):
    from apps.warehouse.services.assignment import AssignmentLifecycleService
    a = AssignmentLifecycleService.assign(actor, warehouse=warehouse, user=third_user, is_primary=True)
    assignment.refresh_from_db()
    assert assignment.is_primary is False
    assert a.is_primary is True


def test_update_role(actor, assignment):
    from apps.warehouse.services.assignment import AssignmentLifecycleService
    a = AssignmentLifecycleService.update_role(actor, assignment=assignment, role="supervisor")
    assert a.role == "supervisor"


def test_set_primary(actor, warehouse, assignment, third_user):
    from apps.warehouse.services.assignment import AssignmentLifecycleService
    second = AssignmentLifecycleService.assign(actor, warehouse=warehouse, user=third_user)
    a = AssignmentLifecycleService.set_primary(actor, assignment=second)
    assignment.refresh_from_db()
    assert assignment.is_primary is False
    assert a.is_primary is True


def test_suspend(actor, assignment):
    from apps.warehouse.services.assignment import AssignmentLifecycleService
    a = AssignmentLifecycleService.suspend(actor, assignment=assignment)
    assert a.status == "suspended"
    assert a.is_primary is False


def test_resume(actor, assignment):
    from apps.warehouse.services.assignment import AssignmentLifecycleService
    AssignmentLifecycleService.suspend(actor, assignment=assignment)
    a = AssignmentLifecycleService.resume(actor, assignment=assignment)
    assert a.status == "active"


def test_revoke(actor, assignment):
    from apps.warehouse.services.assignment import AssignmentLifecycleService
    a = AssignmentLifecycleService.revoke(actor, assignment=assignment)
    assert a.status == "revoked"
    assert a.revoked_at is not None


def test_revoke_idempotent(actor, assignment):
    from apps.warehouse.services.assignment import AssignmentLifecycleService
    AssignmentLifecycleService.revoke(actor, assignment=assignment)
    a = AssignmentLifecycleService.revoke(actor, assignment=assignment)
    assert a.status == "revoked"


def test_soft_delete_forces_revoke(actor, assignment):
    from apps.warehouse.services.assignment import AssignmentLifecycleService
    a = AssignmentLifecycleService.soft_delete(actor, assignment=assignment)
    assert a.is_deleted is True
    assert a.status == "revoked"