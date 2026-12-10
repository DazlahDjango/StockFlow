import pytest


pytestmark = pytest.mark.django_db


@pytest.fixture
def scoped_user(db):
    from apps.accounts.models import User
    return User.objects.create_user(email="scoped@test.local", username="scoped_user", password="test-pass-123")


@pytest.fixture
def scoped_membership(tenant, scoped_user):
    from apps.tenants.models import TenantMembership
    return TenantMembership.objects.create(
        tenant=tenant,
        user=scoped_user,
        role="warehouse_staff",
        status="active",
        is_active=True,
    )


@pytest.fixture
def second_warehouse(tenant, actor):
    from apps.warehouse.models import Warehouse, WarehouseSettings
    from apps.warehouse.constants import WarehouseStatus
    w = Warehouse.objects.create(
        tenant=tenant,
        code="WH-SECOND",
        slug="second-warehouse",
        name="Second Warehouse",
        status=WarehouseStatus.ACTIVE,
        created_by=actor.user,
        updated_by=actor.user,
    )
    WarehouseSettings.objects.create(tenant=tenant, warehouse=w, created_by=actor.user, updated_by=actor.user)
    return w


@pytest.fixture
def scope_assignment(warehouse, scoped_user, actor):
    from apps.warehouse.models import UserWarehouseAssignment
    from apps.warehouse.constants import AssignmentRole, AssignmentStatus
    return UserWarehouseAssignment.objects.create(
        tenant=warehouse.tenant,
        warehouse=warehouse,
        user=scoped_user,
        role=AssignmentRole.OPERATOR,
        status=AssignmentStatus.ACTIVE,
        created_by=actor.user,
        updated_by=actor.user,
    )


def test_scoped_user_can_access_assigned_warehouse(api_client_for, scoped_user, scoped_membership, scope_assignment, warehouse, tenant):
    client = api_client_for(scoped_user)
    response = client.get(f"/api/t/{tenant.slug}/warehouse/warehouses/{warehouse.pk}/locations/")
    assert response.status_code == 200


def test_scoped_user_cannot_access_unassigned_warehouse(api_client_for, scoped_user, scoped_membership, scope_assignment, second_warehouse, tenant):
    client = api_client_for(scoped_user)
    response = client.get(f"/api/t/{tenant.slug}/warehouse/warehouses/{second_warehouse.pk}/locations/")
    assert response.status_code in (403, 404)
    assert response.json()["error"]["code"] in ("warehouse_scope_denied", "warehouse_permission_denied", "warehouse_not_found")


def test_assignment_scope_service_returns_assigned_ids(scope_assignment, tenant, scoped_user, warehouse):
    from apps.warehouse.services.assignment import AssignmentScopeService
    ids = AssignmentScopeService.warehouse_ids_for_user(tenant, scoped_user)
    assert warehouse.pk in ids


def test_assignment_scope_service_empty_when_user_none(tenant):
    from apps.warehouse.services.assignment import AssignmentScopeService
    assert AssignmentScopeService.warehouse_ids_for_user(tenant, None) == frozenset()


def test_assignment_scope_service_empty_when_tenant_none():
    from apps.warehouse.services.assignment import AssignmentScopeService
    assert AssignmentScopeService.warehouse_ids_for_user(None, None) == frozenset()