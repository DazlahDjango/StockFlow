import pytest
from apps.accounts.services.auth.session import SessionService
from apps.accounts.tests.factories import UserFactory

pytestmark = pytest.mark.django_db


class TestSessionViewSet:
    def test_list_own_sessions(self, authenticated_tenant_client, tenant, active_tenant_user):
        res = authenticated_tenant_client.get(
            f"/api/t/{tenant.slug}/accounts/users/{active_tenant_user.id}/sessions/",
        )
        assert res.status_code == 200
        assert isinstance(res.json()["data"], list)
        assert len(res.json()["data"]) >= 1

    def test_cannot_list_others_sessions_as_non_admin(self, client, tenant, active_tenant_user):
        from apps.accounts.constants import UserStatus
        from apps.tenants.models import TenantMembership
        member = UserFactory(status=UserStatus.ACTIVE, is_email_verified=True)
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
        res = client.get(
            f"/api/t/{tenant.slug}/accounts/users/{active_tenant_user.id}/sessions/",
        )
        assert res.status_code == 403


class TestRevokeAllSessions:
    def test_revoke_all_keeps_current(self, authenticated_tenant_client, tenant):
        res = authenticated_tenant_client.post(
            f"/api/t/{tenant.slug}/accounts/me/sessions/revoke-all/",
            {"exclude_current": True},
            content_type="application/json",
        )
        assert res.status_code == 200
        assert "revoked" in res.json()["data"]