import pytest


pytestmark = pytest.mark.django_db


def test_list_assignments(api_client_for, owner_user, assignment, assignment_url):
    client = api_client_for(owner_user)
    response = client.get(assignment_url)
    assert response.status_code == 200
    body = response.json()
    assert body["meta"]["count"] == 1


def test_create_assignment(api_client_for, owner_user, third_user, tenant, assignment_url):
    from apps.tenants.models import TenantMembership
    TenantMembership.objects.create(tenant=tenant, user=third_user, role="warehouse_staff", status="active", is_active=True)
    client = api_client_for(owner_user)
    response = client.post(assignment_url, {"user": str(third_user.pk), "role": "operator"}, format="json")
    assert response.status_code == 201
    body = response.json()["data"]
    assert body["user_id"] == str(third_user.pk)
    assert body["status"] == "active"


def test_create_duplicate_assignment_returns_409(api_client_for, owner_user, assignment, third_user, tenant, assignment_url):
    from apps.tenants.models import TenantMembership
    TenantMembership.objects.create(tenant=tenant, user=third_user, role="warehouse_staff", status="active", is_active=True)
    client = api_client_for(owner_user)
    client.post(assignment_url, {"user": str(third_user.pk)}, format="json")
    response = client.post(assignment_url, {"user": str(third_user.pk)}, format="json")
    assert response.status_code == 409


def test_create_assignment_cross_tenant_user_returns_404(api_client_for, owner_user, other_user, assignment_url):
    client = api_client_for(owner_user)
    response = client.post(assignment_url, {"user": str(other_user.pk)}, format="json")
    assert response.status_code == 404


def test_update_role(api_client_for, owner_user, assignment, assignment_url):
    client = api_client_for(owner_user)
    response = client.post(f"{assignment_url}{assignment.pk}/update-role/", {"role": "supervisor"}, format="json")
    assert response.status_code == 200
    assert response.json()["data"]["role"] == "supervisor"


def test_suspend_assignment(api_client_for, owner_user, assignment, assignment_url):
    client = api_client_for(owner_user)
    response = client.post(f"{assignment_url}{assignment.pk}/suspend/", {"reason": "leave"}, format="json")
    assert response.status_code == 200
    assert response.json()["data"]["status"] == "suspended"


def test_resume_assignment(api_client_for, owner_user, assignment, assignment_url):
    client = api_client_for(owner_user)
    client.post(f"{assignment_url}{assignment.pk}/suspend/", {}, format="json")
    response = client.post(f"{assignment_url}{assignment.pk}/resume/")
    assert response.status_code == 200
    assert response.json()["data"]["status"] == "active"


def test_revoke_assignment_idempotent(api_client_for, owner_user, assignment, assignment_url):
    client = api_client_for(owner_user)
    response = client.post(f"{assignment_url}{assignment.pk}/revoke/", {}, format="json")
    assert response.status_code == 200
    response = client.post(f"{assignment_url}{assignment.pk}/revoke/", {}, format="json")
    assert response.status_code == 200


def test_bulk_assign(api_client_for, owner_user, third_user, tenant, assignment_url):
    from apps.tenants.models import TenantMembership
    TenantMembership.objects.create(tenant=tenant, user=third_user, role="warehouse_staff", status="active", is_active=True)
    client = api_client_for(owner_user)
    response = client.post(assignment_url + "bulk-assign/", {"users": [str(third_user.pk)], "role": "operator"}, format="json")
    assert response.status_code == 201
    body = response.json()["data"]
    assert body["count"] == 1