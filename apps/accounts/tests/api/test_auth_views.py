import pytest
from rest_framework_simplejwt.tokens import AccessToken

from apps.accounts.constants import TokenScope, UserStatus
from apps.accounts.tests.factories import UserFactory

pytestmark = pytest.mark.django_db


class TestPlatformLogin:
    def test_platform_login_success(self, client, platform_superadmin):
        res = client.post(
            "/api/auth/login/",
            {"email": platform_superadmin.email, "password": "StrongPass!123"},
            content_type="application/json",
        )
        assert res.status_code == 200
        body = res.json()
        assert body["success"] is True
        token = AccessToken(body["data"]["tokens"]["access"])
        assert token["scope"] == TokenScope.PLATFORM
        assert "tenant_id" not in token

    def test_platform_login_rejects_tenant_user(self, client, owner_user):
        owner_user.set_password("StrongPass!123")
        owner_user.is_active = True
        owner_user.save()
        res = client.post(
            "/api/auth/login/",
            {"email": owner_user.email, "password": "StrongPass!123"},
            content_type="application/json",
        )
        assert res.status_code == 401
        assert res.json()["error"]["code"] in ("invalid_credentials", "authentication_failed")

    def test_platform_login_bad_password(self, client, platform_superadmin):
        res = client.post(
            "/api/auth/login/",
            {"email": platform_superadmin.email, "password": "wrong"},
            content_type="application/json",
        )
        assert res.status_code == 401
        assert res.json()["error"]["code"] in ("invalid_credentials", "authentication_failed")


class TestTenantLogin:
    def test_tenant_login_success(self, client, tenant, active_tenant_user):
        res = client.post(
            f"/api/t/{tenant.slug}/accounts/auth/login/",
            {"email": active_tenant_user.email, "password": "StrongPass!123"},
            content_type="application/json",
        )
        assert res.status_code == 200
        body = res.json()
        token = AccessToken(body["data"]["tokens"]["access"])
        assert token["scope"] == TokenScope.TENANT
        assert token["tenant_id"] == str(tenant.id)

    def test_tenant_login_rejects_non_member(self, client, tenant):
        outsider = UserFactory(status=UserStatus.ACTIVE, is_email_verified=True)
        outsider.set_password("StrongPass!123")
        outsider.save()
        res = client.post(
            f"/api/t/{tenant.slug}/accounts/auth/login/",
            {"email": outsider.email, "password": "StrongPass!123"},
            content_type="application/json",
        )
        assert res.status_code == 401

    def test_tenant_login_wrong_tenant_slug(self, client, active_tenant_user):
        res = client.post(
            "/api/t/does-not-exist/accounts/auth/login/",
            {"email": active_tenant_user.email, "password": "StrongPass!123"},
            content_type="application/json",
        )
        assert res.status_code == 403
        assert res.json()["error"]["code"] == "tenant_not_found"


class TestTenantLogout:
    def test_logout_revokes_session(self, authenticated_tenant_client, tenant, active_tenant_user):
        res = authenticated_tenant_client.post(
            f"/api/t/{tenant.slug}/accounts/auth/logout/",
            {}, content_type="application/json",
        )
        assert res.status_code == 200
        assert res.json()["success"] is True

    def test_logout_requires_auth(self, client, tenant):
        res = client.post(
            f"/api/t/{tenant.slug}/accounts/auth/logout/",
            {}, content_type="application/json",
        )
        assert res.status_code == 401


class TestTenantRefresh:
    def test_refresh_rotates_token(self, client, tenant, active_tenant_user):
        login = client.post(
            f"/api/t/{tenant.slug}/accounts/auth/login/",
            {"email": active_tenant_user.email, "password": "StrongPass!123"},
            content_type="application/json",
        )
        refresh = login.json()["data"]["tokens"]["refresh"]
        res = client.post(
            f"/api/t/{tenant.slug}/accounts/auth/refresh/",
            {"refresh": refresh},
            content_type="application/json",
        )
        assert res.status_code == 200
        new_tokens = res.json()["data"]["tokens"]
        assert new_tokens["refresh"] != refresh


class TestPlatformRefresh:
    def test_platform_refresh_rotates(self, client, platform_superadmin):
        login = client.post(
            "/api/auth/login/",
            {"email": platform_superadmin.email, "password": "StrongPass!123"},
            content_type="application/json",
        )
        refresh = login.json()["data"]["tokens"]["refresh"]
        res = client.post(
            "/api/auth/refresh/",
            {"refresh": refresh},
            content_type="application/json",
        )
        assert res.status_code == 200


class TestLockoutCheck:
    def test_admin_can_check_lockout(self, authenticated_tenant_client, tenant):
        res = authenticated_tenant_client.post(
            f"/api/t/{tenant.slug}/accounts/auth/lockout/check/",
            {"email": "someone@test.local"},
            content_type="application/json",
        )
        assert res.status_code == 200
        assert "locked" in res.json()["data"]

    def test_non_admin_cannot_check_lockout(self, client, tenant, active_tenant_user):
        # Create non-admin user, log in, try to check lockout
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
        res = client.post(
            f"/api/t/{tenant.slug}/accounts/auth/lockout/check/",
            {"email": "x@x.com"},
            content_type="application/json",
        )
        assert res.status_code == 403