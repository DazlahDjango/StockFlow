import pytest
from apps.accounts.constants import UserStatus
from apps.accounts.tests.factories import UserFactory
from apps.tenants.models import TenantMembership

pytestmark = pytest.mark.django_db


class TestMeView:
    def test_me_returns_current_user(self, authenticated_tenant_client, tenant, active_tenant_user):
        res = authenticated_tenant_client.get(
            f"/api/t/{tenant.slug}/accounts/me/",
        )
        assert res.status_code == 200
        assert res.json()["data"]["id"] == str(active_tenant_user.id)

    def test_me_requires_auth(self, client, tenant):
        res = client.get(f"/api/t/{tenant.slug}/accounts/me/")
        assert res.status_code == 401


class TestUserViewSet:
    def test_list_users(self, authenticated_tenant_client, tenant, active_tenant_user):
        res = authenticated_tenant_client.get(
            f"/api/t/{tenant.slug}/accounts/users/",
        )
        assert res.status_code == 200
        assert "pagination" in res.json()
        user_ids = [u["id"] for u in res.json()["data"]]
        assert str(active_tenant_user.id) in user_ids

    def test_retrieve_user(self, authenticated_tenant_client, tenant, active_tenant_user):
        res = authenticated_tenant_client.get(
            f"/api/t/{tenant.slug}/accounts/users/{active_tenant_user.id}/",
        )
        assert res.status_code == 200
        assert res.json()["data"]["email"] == active_tenant_user.email

    def test_retrieve_404_unknown(self, authenticated_tenant_client, tenant):
        res = authenticated_tenant_client.get(
            f"/api/t/{tenant.slug}/accounts/users/00000000-0000-0000-0000-000000000000/",
        )
        assert res.status_code == 404

    def test_update_self(self, authenticated_tenant_client, tenant, active_tenant_user):
        res = authenticated_tenant_client.patch(
            f"/api/t/{tenant.slug}/accounts/users/{active_tenant_user.id}/",
            {"first_name": "NewFirst"},
            content_type="application/json",
        )
        assert res.status_code == 200
        active_tenant_user.refresh_from_db()
        assert active_tenant_user.first_name == "NewFirst"

    def test_non_admin_cannot_delete_other_user(self, client, tenant, active_tenant_user):
        from apps.accounts.tests.factories import UserFactory as UF
        member = UF(status=UserStatus.ACTIVE, is_email_verified=True)
        member.set_password("StrongPass!123")
        member.save()
        TenantMembership.objects.create_membership(
            tenant=tenant,
            user=member,
            role="member",
            status="active",
            is_active=True,
        )
        login = client.post(
            f"/api/t/{tenant.slug}/accounts/auth/login/",
            {"email": member.email, "password": "StrongPass!123"},
            content_type="application/json",
        )
        token = login.json()["data"]["tokens"]["access"]
        client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
        target = UF()
        TenantMembership.objects.create_membership(
            tenant=tenant,
            user=target,
            role="member",
            status="active",
            is_active=True,
        )
        res = client.delete(
            f"/api/t/{tenant.slug}/accounts/users/{target.id}/",
        )
        assert res.status_code == 403