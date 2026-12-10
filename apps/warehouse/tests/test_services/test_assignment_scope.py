import pytest


pytestmark = pytest.mark.django_db


def test_warehouse_ids_for_user(assignment, tenant, owner_user, warehouse):
    from apps.warehouse.services.assignment import AssignmentScopeService
    ids = AssignmentScopeService.warehouse_ids_for_user(tenant, owner_user)
    assert warehouse.pk in ids


def test_warehouse_ids_for_user_none_returns_empty(tenant):
    from apps.warehouse.services.assignment import AssignmentScopeService
    assert AssignmentScopeService.warehouse_ids_for_user(tenant, None) == frozenset()


def test_warehouse_ids_for_tenant_none_returns_empty():
    from apps.warehouse.services.assignment import AssignmentScopeService
    assert AssignmentScopeService.warehouse_ids_for_user(None, None) == frozenset()


def test_has_assignment(assignment, tenant, owner_user, warehouse):
    from apps.warehouse.services.assignment import AssignmentScopeService
    assert AssignmentScopeService.has_assignment(tenant, owner_user, warehouse) is True


def test_role_for_user(assignment, tenant, owner_user, warehouse):
    from apps.warehouse.services.assignment import AssignmentScopeService
    assert AssignmentScopeService.role_for_user(tenant, owner_user, warehouse) == "manager"