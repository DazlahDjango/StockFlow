import pytest
from apps.accounts.tests.factories import RoleFactory, PermissionFactory

pytestmark = pytest.mark.django_db


class TestRoleViewSet:
    def test_list_roles(self, authenticated_tenant_client, tenant):
        RoleFactory(tenant=tenant, code="custom_role", name="Custom Role")
        res = authenticated_tenant_client.get(
            f"/api/t/{tenant.slug}/accounts/roles/",
        )
        assert res.status_code == 200
        assert len(res.json()["data"]) >= 1

    def test_create_role(self, authenticated_tenant_client, tenant):
        perm = PermissionFactory(tenant=tenant, code="custom.read")
        res = authenticated_tenant_client.post(
            f"/api/t/{tenant.slug}/accounts/roles/",
            {
                "code": "new_role",
                "name": "New Role",
                "permission_codes": ["custom.read"],
            },
            content_type="application/json",
        )
        assert res.status_code == 201
        body = res.json()["data"]
        assert body["code"] == "new_role"

    def test_cannot_delete_system_role(self, authenticated_tenant_client, tenant):
        system_role = RoleFactory(tenant=tenant, code="system_role", name="System", is_system=True)
        res = authenticated_tenant_client.delete(
            f"/api/t/{tenant.slug}/accounts/roles/{system_role.id}/",
        )
        assert res.status_code == 403