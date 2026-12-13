import pytest
from rest_framework_simplejwt.tokens import AccessToken

from apps.accounts.constants import TokenScope, UserStatus
from apps.accounts.models import Session
from apps.accounts.tests.factories import UserFactory
from apps.common.constants import UserRole
from apps.tenants.constants import MembershipStatus
from apps.tenants.models import TenantMembership

pytestmark = pytest.mark.django_db


@pytest.fixture(autouse=True)
def disable_auth_throttles_for_flow_tests(monkeypatch):
    from apps.accounts.api.throttles import LoginIpThrottle, LoginThrottle, MFAVerifyThrottle

    for throttle in (LoginIpThrottle, LoginThrottle, MFAVerifyThrottle):
        monkeypatch.setattr(throttle, "allow_request", lambda self, request, view: True)


def _add_tenant_membership(user, tenant):
    TenantMembership.objects.create_membership(
        tenant=tenant,
        user=user,
        role=UserRole.WAREHOUSE_STAFF,
        status=MembershipStatus.ACTIVE,
        is_active=True,
    )


class TestTenantLoginEndToEnd:
    def test_full_tenant_login_via_http(self, client, tenant, owner_user):
        _add_tenant_membership(owner_user, tenant)
        owner_user.status = UserStatus.ACTIVE
        owner_user.is_email_verified = True
        owner_user.is_active = True
        owner_user.set_password("StrongPass!123")
        owner_user.save()

        response = client.post(
            f"/api/t/{tenant.slug}/accounts/auth/login/",
            {"email": owner_user.email, "password": "StrongPass!123"},
            content_type="application/json",
        )
        assert response.status_code == 200
        data = response.json()["data"]

        access = AccessToken(data["tokens"]["access"])
        assert access["scope"] == TokenScope.TENANT
        assert access["tenant_id"] == str(tenant.id)

        session = Session.objects.get(pk=data["session"]["id"])
        assert session.user_id == owner_user.id
        assert session.tenant_id == tenant.id
        assert session.token_jti == access["jti"]


class TestPlatformLoginEndToEnd:
    def test_full_platform_login_via_http(self, client):
        from apps.accounts.models import User
        User.objects.create_platform_superadmin(
            email="platform@test.local",
            username="platform",
            password="StrongPass!123",
        )
        response = client.post(
            "/api/auth/login/",
            {"email": "platform@test.local", "password": "StrongPass!123"},
            content_type="application/json",
        )
        assert response.status_code == 200
        access = AccessToken(response.json()["data"]["tokens"]["access"])
        assert access["scope"] == TokenScope.PLATFORM
        assert "tenant_id" not in access


class TestFullMfaFlow:
    def test_mfa_enroll_login_verify(self, client, tenant, owner_user):
        import pyotp
        from apps.accounts.services.auth.mfa import MFAService

        _add_tenant_membership(owner_user, tenant)
        owner_user.status = UserStatus.ACTIVE
        owner_user.is_email_verified = True
        owner_user.is_active = True
        owner_user.set_password("StrongPass!123")
        owner_user.save()

        enroll = MFAService.enroll_totp(user=owner_user, tenant=tenant)
        MFAService.confirm_totp(
            user=owner_user, tenant=tenant,
            device_id=enroll["device_id"],
            code=pyotp.TOTP(enroll["secret"]).now(),
        )

        first = client.post(
            f"/api/t/{tenant.slug}/accounts/auth/login/",
            {"email": owner_user.email, "password": "StrongPass!123"},
            content_type="application/json",
        )
        assert first.status_code == 200
        assert first.json()["data"]["mfa_required"] is True

        verify = client.post(
            f"/api/t/{tenant.slug}/accounts/auth/mfa/verify/",
            {
                "mfa_token": first.json()["data"]["mfa_token"],
                "code": pyotp.TOTP(enroll["secret"]).now(),
            },
            content_type="application/json",
        )
        assert verify.status_code == 200
        assert verify.json()["data"]["tokens"]["access"]