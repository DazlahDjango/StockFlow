import pytest
from apps.accounts.tests.factories import PermissionFactory

pytestmark = pytest.mark.django_db


class TestPermissionViewSet:
    def test_list_permissions(self, authenticated_tenant_client, tenant):
        PermissionFactory(tenant=tenant, code="test.read")
        res = authenticated_tenant_client.get(
            f"/api/t/{tenant.slug}/accounts/permissions/",
        )
        assert res.status_code == 200

    def test_create_not_allowed(self, authenticated_tenant_client, tenant):
        res = authenticated_tenant_client.post(
            f"/api/t/{tenant.slug}/accounts/permissions/",
            {"code": "new.perm", "name": "New", "resource": "new", "action": "read"},
            content_type="application/json",
        )
        assert res.status_code in (403, 405)

    def test_delete_not_allowed(self, authenticated_tenant_client, tenant):
        perm = PermissionFactory(tenant=tenant)
        res = authenticated_tenant_client.delete(
            f"/api/t/{tenant.slug}/accounts/permissions/{perm.id}/",
        )
        assert res.status_code in (403, 405)